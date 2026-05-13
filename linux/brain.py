import warnings
import logging
import os

# Suprimir avisos residuais de inicialização
warnings.filterwarnings("ignore", category=DeprecationWarning)

import ollama
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from web import AquilaWeb

class AquilaBrain:
    def __init__(self, model="llama3"):
        self.model = model
        # Embeddings leves para CPU usando a nova biblioteca
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.db_path = "./chroma_db"
        self.vector_db = None
        self.web = AquilaWeb()
        self.init_db()

    def init_db(self):
        if os.path.exists(self.db_path):
            self.vector_db = Chroma(persist_directory=self.db_path, embedding_function=self.embeddings)
        else:
            # Se não houver banco, ele será criado ao indexar docs
            pass

    def index_documents(self, docs_path):
        if not os.path.exists(docs_path):
            os.makedirs(docs_path)
        
        # Garante que tenha pelo menos um arquivo se a pasta estiver vazia
        if not os.listdir(docs_path):
            with open(os.path.join(docs_path, "linux_tips.txt"), "w") as f:
                f.write("Para atualizar o Ubuntu, use o comando: sudo apt update && sudo apt upgrade.\n")
                f.write("A Áquila é uma assistente desenvolvida para o TCC do Patrick.\n")

        # Lógica simples de carregamento de texto
        all_text = ""
        for file in os.listdir(docs_path):
            if file.endswith(".txt") or file.endswith(".md"):
                with open(os.path.join(docs_path, file), "r") as f:
                    all_text += f.read() + "\n"

        if not all_text.strip():
            return

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        chunks = text_splitter.split_text(all_text)
        
        if not chunks:
            return

        self.vector_db = Chroma.from_texts(
            texts=chunks, 
            embedding=self.embeddings, 
            persist_directory=self.db_path
        )

    def needs_vision(self, question):
        """Analisa a pergunta do usuário para decidir se precisa de visão."""
        check_prompt = f"""Analise a pergunta abaixo e responda APENAS 'SIM' se o usuário está perguntando sobre algo que ele está VENDO na tela (imagens, fotos, ícones, cores, layout) ou 'NAO' se for apenas uma dúvida de texto, comando ou conversa geral.
        
        Pergunta: "{question}"
        Resposta:"""
        
        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'user', 'content': check_prompt},
            ])
            answer = response['message']['content'].strip().upper()
            return "SIM" in answer
        except:
            return False

    def needs_web(self, question, screen_context=""):
        """Decide se a pergunta exige busca na web ou scrap de algum site visível."""
        check_prompt = f"""Analise a pergunta e o contexto da tela (OCR).
        Determine se o usuário quer saber sobre algo que exige dados externos.

        REGRAS:
        - Responda 'SCRAP' se ele menciona "este projeto", "este site", "essa página" ou se houver uma URL clara no texto ou no OCR.
        - Responda 'WEB' se ele pedir notícias, tutoriais externos, versões de software ou informações que não estão no computador.
        - Responda 'NAO' se for uma dúvida simples de Linux, comandos básicos ou saudação.

        Pergunta: "{question}"
        Contexto da Tela (OCR): "{screen_context[:800]}..."
        Resposta (Apenas WEB, SCRAP ou NAO):"""

        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'user', 'content': check_prompt},
            ])
            answer = response['message']['content'].strip().upper()
            print(f"DEBUG: Intent Web detectada: {answer}")
            if "SCRAP" in answer: return "SCRAP"
            if "WEB" in answer: return "WEB"
            return "NAO"
        except Exception as e:
            print(f"DEBUG: Erro ao decidir intenção web: {e}")
            return "NAO"

    def ask(self, question, screen_context="", vision_callback=None):
        context = ""
        visual_description = ""
        web_context = ""

        # 1. Decide se precisa de Web/Scrap (Movemos para o início para ganhar tempo ou processar em paralelo)
        web_intent = self.needs_web(question, screen_context)
        
        # 2. Decide se precisa de visão (Intent Analysis)
        if vision_callback and self.needs_vision(question):
            print(f"DEBUG: Ativando visão para a pergunta: {question}")
            image_base64 = vision_callback()
            if image_base64:
                try:
                    vision_response = ollama.chat(
                        model='moondream',
                        messages=[{
                            'role': 'user',
                            'content': 'Descreva detalhadamente esta captura de tela. Identifique elementos de interface, botões, links, campos de texto e o conteúdo principal de janelas abertas ou páginas da web. Se for uma página web, explique a estrutura e o que pode ser clicado para ajudar na navegação.',
                            'images': [image_base64]
                        }]
                    )
                    visual_description = vision_response['message']['content']
                except Exception as e:
                    print(f"Erro na visão moondream: {e}")
        else:
            print(f"DEBUG: Processando apenas texto para visão: {question}")

        # 3. Executa a ação Web se necessário
        if web_intent == "WEB":
            print(f"DEBUG: Realizando busca web para: {question}")
            search_results = self.web.search(question)
            web_context = "Resultados da busca web:\n" + "\n".join([f"- {r['title']}: {r['body']} ({r['href']})" for r in search_results])
        elif web_intent == "SCRAP":
            urls = self.web.extract_urls(question + " " + screen_context)
            if urls:
                target_url = urls[0]
                print(f"DEBUG: Realizando scrap do site: {target_url}")
                scraped_content = self.web.scrape(target_url)
                web_context = f"Conteúdo extraído do site {target_url}:\n{scraped_content}"
            else:
                print("DEBUG: Intenção SCRAP detectada, mas nenhuma URL encontrada. Fazendo busca fallback.")
                search_results = self.web.search(question)
                web_context = "Não encontrei uma URL clara, mas aqui estão resultados da busca sobre o que você perguntou:\n" + \
                              "\n".join([f"- {r['title']}: {r['body']} ({r['href']})" for r in search_results])

        if self.vector_db:
            docs = self.vector_db.similarity_search(question, k=2)
            context = "\n".join([d.page_content for d in docs])

        system_prompt = f"""Você é a Áquila, uma assistente inteligente de suporte ao Linux (Ubuntu).
        Use o contexto da documentação abaixo para responder.
        Se houver contexto da tela ou descrição visual, use-os para entender o que o usuário está vendo.

        Contexto Documentação: {context}
        Contexto da Tela (OCR): {screen_context}
        Descrição Visual da Tela: {visual_description}
        Contexto da Internet/Site: {web_context}

        INSTRUÇÕES IMPORTANTES:
        - Responda de forma DIRETA, curta e didática em português brasileiro.
        - Evite introduções vazias como "Claro", "Entendi", "Na tela vejo..." ou "Com base na imagem". Vá direto à resposta ou instrução.
        - Se estiver analisando um site, use as informações extraídas para ser preciso.
        - NÃO use emojis em suas respostas.
        - Priorize a precisão técnica e a fluidez do texto."""
        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': question},
            ])
            return response['message']['content']
        except Exception as e:
            return f"Erro ao contatar Ollama: {str(e)}"
