import warnings
warnings.filterwarnings("ignore")
import ollama
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os

class AquilaBrain:
    def __init__(self, model="llama3"):
        import warnings
        warnings.filterwarnings("ignore")
        self.model = model
        # Embeddings leves para CPU
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.db_path = "./chroma_db"
        self.vector_db = None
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

    def ask(self, question, screen_context="", vision_callback=None):
        context = ""
        visual_description = ""

        # 1. Decide se precisa de visão (Intent Analysis)
        if vision_callback and self.needs_vision(question):
            print(f"DEBUG: Ativando visão para a pergunta: {question}")
            image_base64 = vision_callback() # Só tira o print se precisar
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
            print(f"DEBUG: Processando apenas texto para: {question}")

        if self.vector_db:
            docs = self.vector_db.similarity_search(question, k=2)
            context = "\n".join([d.page_content for d in docs])

        system_prompt = f"""Você é a Áquila, uma assistente inteligente de suporte ao Linux (Ubuntu).
        Use o contexto da documentação abaixo para responder. 
        Se houver contexto da tela ou descrição visual, use-os para entender o que o usuário está vendo.
        
        Contexto Documentação: {context}
        Contexto da Tela (OCR): {screen_context}
        Descrição Visual da Tela: {visual_description}
        
        INSTRUÇÕES IMPORTANTES:
        - Responda de forma curta, didática e em português brasileiro.
        - NÃO use emojis em suas respostas, pois o texto será lido por um sintetizador de voz e deve manter a máxima clareza na leitura.
        - Priorize a precisão técnica e a fluidez do texto."""

        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': question},
            ])
            return response['message']['content']
        except Exception as e:
            return f"Erro ao contatar Ollama: {str(e)}"
