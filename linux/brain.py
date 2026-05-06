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

    def ask(self, question, screen_context=""):
        context = ""
        if self.vector_db:
            docs = self.vector_db.similarity_search(question, k=2)
            context = "\n".join([d.page_content for d in docs])

        system_prompt = f"""Você é a Áquila, uma assistente inteligente de suporte ao Linux (Ubuntu).
        Use o contexto da documentação abaixo para responder. 
        Se houver contexto da tela, use-o para entender o que o usuário está vendo.
        
        Contexto Documentação: {context}
        Contexto da Tela (OCR): {screen_context}
        
        Responda de forma curta, didática e em português brasileiro."""

        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': question},
            ])
            return response['message']['content']
        except Exception as e:
            return f"Erro ao contatar Ollama: {str(e)}"
