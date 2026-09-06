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
    import pygetwindow as gw
    _HAS_RAG = True
except ImportError:
    _HAS_RAG = False
    gw = None

def _find_opencode():
    import shutil
    # Prefere o binario .exe REAL ao .CMD/.cmd (wrapper de lote do npm).
    # O .CMD trunca/corrompe prompts longos ao passar pelo cmd.exe, fazendo o
    # opencode cair no agente padrao por nao receber a pergunta completa.
    npm_dir = os.path.join(os.environ.get("APPDATA", ""), "npm")
    exe_candidates = [
        os.path.join(npm_dir, "node_modules", "opencode-ai", "bin", "opencode.exe"),
    ]
    for c in exe_candidates:
        if os.path.isfile(c):
            return c
    found = shutil.which("opencode")
    if found:
        # se resolveu para um .cmd, tenta achar o .exe real
        if found.lower().endswith((".cmd", ".bat")):
            base = os.path.dirname(found)
            alt = os.path.join(base, "node_modules", "opencode-ai", "bin", "opencode.exe")
            if os.path.isfile(alt):
                return alt
        return found
    for candidate in [
        os.path.join(npm_dir, "opencode.cmd"),
        os.path.join(npm_dir, "opencode"),
        "opencode.cmd",
    ]:
        if os.path.isfile(candidate):
            return candidate
    return "opencode"

_OPENCODE_CMD = _find_opencode()

DOCS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "windows_docs_cleaned")
CHROMA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "chroma_db")

# Diretorio raiz do projeto: onde estao opencode.jsonc e .opencode/agents/.
# O opencode precisa rodar AQUI para carregar o agente "aquila"; caso contrario
# cai no agente padrao (coding) e alucina/le arquivos do sistema.
PROJECT_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

def _detect_windows_version():
    try:
        from win_utils import get_windows_version
        v = get_windows_version()
        if v and v.get("is_win11"):
            return f"Windows 11 {v['display_version']} (build {v['build']})"
        return ""
    except:
        return ""

class AquilaBrain:
    def __init__(self):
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
        legacy_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
        self.index_documents(legacy_path)

    def index_documents(self, docs_path):
        if not _HAS_RAG or not hasattr(self, 'embeddings'):
            return
        if not os.path.exists(docs_path):
            os.makedirs(docs_path, exist_ok=True)

        if not os.listdir(docs_path):
            with open(os.path.join(docs_path, "windows_dicas.txt"), "w") as f:
                f.write("Para abrir o Gerenciador de Tarefas no Windows 11, pressione Ctrl+Shift+Esc.\n")
                f.write("Para verificar a versao do Windows, pressione Win+R e digite 'winver'.\n")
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

    def get_active_window_context(self):
        if not _HAS_RAG or gw is None:
            return ""
        try:
            window = gw.getActiveWindow()
            if window:
                return f"Janela ativa atual: {window.title}"
            return "Nenhuma janela ativa detectada."
        except:
            return "Nao foi possivel obter a janela ativa."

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
        active_window = self.get_active_window_context()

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
{version or "Windows 11 (versao nao detectada)"}

[Janela Ativa]
{active_window}

[Texto OCR da Tela]
{screen_context}

[Descricao Visual (BLIP)]
{visual_description}

{question_label}"""

        cmd = [
            _OPENCODE_CMD, "run", full_prompt,
            "--agent", "aquila",
            "--model", "omniroute/auto/chat",
            "--format", "json",
            "--dangerously-skip-permissions"
        ]
        if image_path and os.path.exists(image_path):
            cmd.extend(["--file", image_path])

        try:
            os.environ["OPENCODE_CLI_DISABLE_TITLE"] = "1"
            cmd_env = {**os.environ}
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=None,
                env=cmd_env,
                cwd=PROJECT_DIR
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
