import warnings
import logging
import os
import subprocess
import json
import tempfile
import base64
import io
from PIL import Image

warnings.filterwarnings("ignore", category=DeprecationWarning)

try:
    from langchain_chroma import Chroma
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    _HAS_RAG = True
except ImportError:
    _HAS_RAG = False

DOCS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "windows_docs_cleaned")
CHROMA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "chroma_db")

def _detect_windows_version():
    return ""

class AquilaBrain:
    def __init__(self, model="llama3"):
        self.model = model
        self.db_path = CHROMA_DIR
        self.vector_db = None
        self._blip_processor = None
        self._blip_model = None
        if _HAS_RAG:
            try:
                self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
                self._try_load_existing_db()
                if self.vector_db is None:
                    self.init_db()
            except Exception:
                pass

    def _try_load_existing_db(self):
        if os.path.exists(self.db_path):
            try:
                self.vector_db = Chroma(persist_directory=self.db_path, embedding_function=self.embeddings)
            except Exception:
                pass

    def init_db(self):
        """Fallback: lê docs/ local e indexa."""
        legacy_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
        self.index_documents(legacy_path)

    def index_documents(self, docs_path):
        if not _HAS_RAG or not hasattr(self, 'embeddings'):
            return
        if not os.path.exists(docs_path):
            os.makedirs(docs_path, exist_ok=True)

        if not os.listdir(docs_path):
            with open(os.path.join(docs_path, "linux_tips.txt"), "w") as f:
                f.write("Para atualizar o Ubuntu, use o comando: sudo apt update && sudo apt upgrade.\n")
                f.write("A Aquila e uma assistente desenvolvida para o TCC do Patrick.\n")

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
            persist_directory=CHROMA_DIR
        )

    def _save_base64_to_tempfile(self, base64_str):
        try:
            img_data = base64.b64decode(base64_str)
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg", prefix="aquila_")
            tmp.write(img_data)
            tmp.close()
            return tmp.name
        except Exception as e:
            print(f"Erro ao salvar imagem temporaria: {e}")
            return None

    def _parse_opencode_response(self, result):
        response_text = ""
        for line in result.stdout.strip().split("\n"):
            if not line:
                continue
            try:
                event = json.loads(line)
                if event.get("type") == "text":
                    part = event.get("part", {})
                    text = part.get("text", "") if isinstance(part, dict) else ""
                    if text:
                        response_text += text
            except json.JSONDecodeError:
                continue

        if response_text.strip():
            return response_text.strip()

        if result.stderr and "Error" in result.stderr:
            return f"Erro: {result.stderr.strip()}"
        return result.stdout.strip() or "A Aquila nao conseguiu processar sua pergunta."

    def ask(self, question, screen_context="", vision_callback=None, spoken=False):
        version = _detect_windows_version()
        context = ""

        if self.vector_db:
            try:
                docs = self.vector_db.similarity_search(question, k=3)
                context = "\n".join([d.page_content for d in docs])
            except Exception:
                pass

        if spoken:
            question_label = f"""[Texto FALADO pelo usuario]
O usuario falou a seguinte mensagem em voz alta (em vez de digitar). Pode haver erros de transcricao, gírias, sotaque ou palavras nem captadas corretamente. Interprete a intencao real da pessoa e responda de forma didatica e paciente.
Fala do usuario: {question}"""
        else:
            question_label = f"Pergunta do Usuario:\n{question}"

        image_path = None
        visual_description = ""
        if vision_callback:
            try:
                img_base64 = vision_callback()
                if img_base64:
                    image_path = self._save_base64_to_tempfile(img_base64)
                    try:
                        if self._blip_processor is None:
                            from transformers import BlipProcessor, BlipForConditionalGeneration
                            self._blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
                            self._blip_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
                        img_data = base64.b64decode(img_base64)
                        pil_image = Image.open(io.BytesIO(img_data))
                        inputs = self._blip_processor(pil_image, return_tensors="pt")
                        out = self._blip_model.generate(**inputs, max_new_tokens=100)
                        visual_description = self._blip_processor.decode(out[0], skip_special_tokens=True)
                    except Exception as e:
                        print(f"Erro no BLIP vision: {e}")
            except Exception as e:
                print(f"Erro ao capturar tela: {e}")

        full_prompt = f"""[Contexto da Documentacao do Windows]
{context}

[Versao do Sistema]
{version or "Nao detectada (considere Windows 11 mais recente)"}

[Texto OCR da Tela]
{screen_context}

[Descricao Visual (BLIP)]
{visual_description}

Pergunta do Usuario:
{question_label}"""

        cmd = [
            "opencode", "run", full_prompt,
            "--agent", "aquila",
            "--format", "json",
            "--dangerously-skip-permissions"
        ]
        if image_path and os.path.exists(image_path):
            cmd.extend(["--file", image_path])

        try:
            os.environ["OPENCODE_CLI_DISABLE_TITLE"] = "1"
            cmd_env = {**os.environ}
            if "DISPLAY" not in cmd_env:
                cmd_env["DISPLAY"] = ":0"
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=None,
                env=cmd_env
            )
            response = self._parse_opencode_response(result)
        except subprocess.TimeoutExpired:
            response = "Ainda estou processando sua pergunta. Os modelos de IA podem levar alguns minutos para raciocinar. Por favor, tente novamente."
        except FileNotFoundError:
            response = "Comando 'opencode' nao encontrado. Verifique se o opencode esta instalado corretamente."
        except Exception as e:
            response = f"Erro ao contactar a Aquila: {str(e)}"
        finally:
            if image_path and os.path.exists(image_path):
                try:
                    os.unlink(image_path)
                except:
                    pass

        return response
