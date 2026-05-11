import warnings
warnings.filterwarnings("ignore")
import ollama
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
import pygetwindow as gw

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

    def get_active_window_context(self):
        """Retorna o título da janela ativa para dar contexto imediato."""
        try:
            window = gw.getActiveWindow()
            if window:
                return f"Janela ativa atual: {window.title}"
            return "Nenhuma janela ativa detectada."
        except:
            return "Não foi possível obter a janela ativa."

    def needs_vision(self, question):
        """Analisa a pergunta do usuário para decidir se precisa de visão."""
        check_prompt = f"""Analise a pergunta e responda APENAS 'SIM' se o usuário pede para descrever, identificar ou analisar algo que ele está VENDO (cores, pessoas, janelas, imagens, ícones). Responda 'NAO' para perguntas gerais ou de texto.
        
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
        active_window = self.get_active_window_context()

        # 1. Decide se precisa de visão (Intent Analysis)
        if vision_callback and self.needs_vision(question):
            print(f"DEBUG: Ativando visão para: {question}")
            image_base64 = vision_callback() 
            if image_base64:
                try:
                    # Prompt otimizado: Curto, focado e descritivo
                    vision_prompt = "Descreva esta imagem de forma objetiva. Se houver pessoas, descreva suas características e ações. Se for uma interface, identifique os elementos principais. Seja conciso."
                    
                    vision_response = ollama.chat(
                        model='moondream',
                        messages=[{
                            'role': 'user',
                            'content': vision_prompt,
                            'images': [image_base64]
                        }]
                    )
                    visual_description = vision_response['message']['content']
                except Exception as e:
                    print(f"Erro na visão moondream: {e}")

        if self.vector_db:
            docs = self.vector_db.similarity_search(question, k=2)
            context = "\n".join([d.page_content for d in docs])

        system_prompt = f"""Você é a Áquila, assistente de suporte inteligente.
        
        CONTEXTO ATUAL DO SISTEMA:
        - {active_window}
        - Texto extraído da tela (OCR): {screen_context}
        - Descrição visual (IA de visão): {visual_description}
        - Base de conhecimento: {context}

        INSTRUÇÕES:
        - Use a 'Descrição visual' para responder perguntas sobre o que o usuário vê (ex: descrever pessoas, artes, ícones).
        - Use a 'Janela ativa' para saber em qual programa o usuário está.
        - Responda em português brasileiro, de forma direta e sem emojis.
        - Se o usuário perguntar sobre algo visual e a descrição estiver disponível, seja detalhista nessa parte."""

        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': question},
            ])
            return response['message']['content']
        except Exception as e:
            return f"Erro ao contatar Ollama: {str(e)}"
