import os
import sys
import contextlib

# Permite importar auto_update.py (fica na raiz do projeto, acima de linux/)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# --- SILENCE ALL STARTUP NOISE (Process Level) ---
with contextlib.redirect_stderr(open(os.devnull, 'w')):
    import warnings
    import logging
    
    os.environ['PYTHONWARNINGS'] = 'ignore'
    os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'
    os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'
    os.environ['HF_HUB_OFFLINE'] = '0'
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN'] = '1'
    os.environ['LANGCHAIN_VERBOSE'] = 'false'

    warnings.filterwarnings("ignore")
    logging.getLogger("transformers").setLevel(logging.ERROR)
    logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
    logging.getLogger("langchain").setLevel(logging.ERROR)
    logging.getLogger("chromadb").setLevel(logging.ERROR)
    
    # Importar bibliotecas pesadas dentro do silêncio
    import markdown
    import asyncio
    import threading
    from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                                 QTextEdit, QLineEdit, QPushButton, QHBoxLayout, QLabel, QFrame)
    from PyQt6.QtCore import Qt, pyqtSignal, QObject, QThread, QPoint, QTimer, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup, QMetaObject, pyqtSlot
    from PyQt6.QtGui import QFont, QColor, QImage, QPixmap, QIcon, QAction, QPainter, QShortcut, QKeySequence
    from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
    import base64
    import io
# ------------------------------------------------

# Rich logging
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.table import Table
from rich.columns import Columns
from rich.align import Align
from datetime import datetime

console = Console()

def print_banner():
    banner = Text(r"""
    █████╗  ██████╗ ██╗   ██╗██╗██╗      █████╗     ██╗ █████╗ 
   ██╔══██╗██╔═══██╗██║   ██║██║██║     ██╔══██╗    ██║██╔══██╗
   ███████║██║   ██║██║   ██║██║██║     ███████║    ██║███████║
   ██╔══██║██║▄▄ ██║██║   ██║██║██║     ██╔══██║    ██║██╔══██║
   ██║  ██║╚██████╔╝╚██████╔╝██║███████╗██║  ██║    ██║██║  ██║
   ╚═╝  ╚═╝ ╚══▀▀═╝  ╚═════╝ ╚═╝╚══════╝╚═╝  ╚═╝    ╚═╝╚═╝  ╚═╝
    """, style="bold cyan")
    
    info_table = Table(show_header=False, border_style="dim")
    info_table.add_row("Versão", "1.1.0")
    info_table.add_row("Motor", "OpenCode Zen")
    info_table.add_row("Agente", "Áquila (aquila.md)")
    info_table.add_row("Voz", "Edge TTS (Thalita)")
    info_table.add_row("Visão", "EasyOCR + BLIP")
    info_table.add_row("Desenvolvedor", "Patrick Vagetti")
    info_table.add_row("Ambiente", "Linux (Ubuntu 26.04)")

    console.print(Align.center(banner))
    console.print(Align.center(Panel(info_table, title="[bold white]SISTEMA INICIALIZADO[/]", border_style="blue", expand=False)))
    console.print("\n")

def log_event(level, message, data=None):
    time_str = datetime.now().strftime("%H:%M:%S")
    symbols = {
        "INFO": "ℹ ",
        "SUCCESS": "✔ ",
        "WARNING": "⚠ ",
        "ERROR": "✖ ",
        "BRAIN": "🧠 "
    }
    colors = {
        "INFO": "cyan",
        "SUCCESS": "green",
        "WARNING": "yellow",
        "ERROR": "red",
        "BRAIN": "magenta"
    }
    
    symbol = symbols.get(level, "• ")
    color = colors.get(level, "blue")
    
    msg = Text()
    msg.append(f"[{time_str}] ", style="dim")
    msg.append(f"{symbol}", style=f"bold {color}")
    msg.append(f"{message}")
    
    if data:
        console.print(msg)
        if isinstance(data, str) and len(data) > 60:
            data = data[:60] + "..."
        console.print(f"  [dim]└─[/] [italic dim]{data}[/]")
    else:
        console.print(msg)

# Importando nossos módulos
from voice import AquilaVoice
from vision import AquilaVision
from brain import AquilaBrain
from character import CharacterWidget
from stt import AquilaSTT, AudioRecorder, UnknownValueError, RequestError

PTT_HOTKEY = "f4"
# Tecla que alterna modo chat (visivel) / modo so fala (so personagem).
CHAT_TOGGLE_HOTKEY = "f3"
# Tecla que move a personagem entre os 4 quadrantes da tela.
MOVE_HOTKEY = "f9"

WELCOME_TEXT = (
    "Olá! Eu sou a Áquila, sua assistente virtual para o computador. "
    "Estou aqui para ajudar você a resolver problemas e aprender a usar o sistema. "
    "É muito fácil conversar comigo! Para falar, segure a tecla F4 do teclado, "
    "fale o que você precisar e solte a tecla quando terminar, e eu vou responder. "
    "Se preferir escrever, é só digitar aqui embaixo e apertar Enter. "
    "Para esconder ou mostrar esta janela de chat, use a tecla F3. "
    "E para me mover pela tela, é só apertar a tecla F9. "
    "Vamos começar! O que você gostaria de saber?"
)

class HotkeyListener(QThread):
    """Thread que escuta a tecla global de push-to-talk.

    Em X11, usa python-xlib para fazer grab passivo APENAS da tecla PTT:
    com owner_events=False o evento nao chega a janela focada, eliminando
    os caracteres estranhos no terminal. Se o grab nao estiver disponivel
    (ex.: Wayland sem XWayland), cai para o pynput.
    """
    pressed = pyqtSignal()
    released = pyqtSignal()
    move_pressed = pyqtSignal()
    chat_toggle_pressed = pyqtSignal()

    # Tempo minimo entre um KeyRelease e o proximo KeyPress para ser
    # considerado release REAL. O auto-repeat do X11 gera pares
    # KeyRelease/KeyPress intercalados (~10-30ms) enquanto a tecla e mantida;
    # sem esse debounce, segurar o R disparava press/release/press/release em
    # loop, fazendo a personagem piscar e mudar de forma.
    #
    # Trade-off conhecido: um novo press <60ms apos o release anterior e
    # engolido (vira uma unica gravacao contínua). E um toque fisicamente
    # raro, e nao ha correcao limpa sem o XKB detectable auto-repeat
    # (indisponivel no python-xlib desta maquina).
    _RELEASE_DEBOUNCE = 0.06

    def __init__(self, key=PTT_HOTKEY, move_key=MOVE_HOTKEY,
                 chat_toggle_key=CHAT_TOGGLE_HOTKEY):
        super().__init__()
        self.key = key
        self.move_key = move_key
        self.chat_toggle_key = chat_toggle_key
        self._stop = False
        self._key_down = False
        self._keycode = 0
        self._move_down = False
        self._move_keycode = 0
        self._chat_toggle_keycode = 0

    # Combinacoes de modificadores para o grab da tecla PTT (0, Shift, Lock,
    # Control, Mod1..Mod5). Sem AnyModifier, que conflita com facilidade
    # quando outro cliente ja reservou a tecla.
    _GRAB_MODS = (0, 1, 2, 4, 8, 16, 32, 64, 128)

    def _ungrab_x11(self, d):
        if d is None:
            return
        try:
            from Xlib.protocol import request
            root = d.screen().root
            for kc in ({self._keycode, self._move_keycode,
                        self._chat_toggle_keycode} - {0}):
                for m in self._GRAB_MODS:
                    request.UngrabKey(
                        display=d.display, grab_window=root.id,
                        key=kc, modifiers=m,
                    )
            d.sync()
        except Exception:
            pass
        try:
            d.close()
        except Exception:
            pass

    def _run_x11(self):
        try:
            from Xlib import display as xdisplay, X, XK
            from Xlib.protocol import request
            import time
        except Exception:
            return False
        d = None
        try:
            d = xdisplay.Display()
            # Engole erros de protocolo (ex.: BadAccess se outro cliente ja
            # reservou a tecla) sem poluir o terminal.
            d.set_error_handler(lambda err, req: 0)
            root = d.screen().root
            keysym = XK.string_to_keysym(self.key.upper())
            keycode = d.keysym_to_keycode(keysym)
            if not keycode:
                return False
            move_keycode = 0
            if self.move_key:
                move_keycode = d.keysym_to_keycode(
                    XK.string_to_keysym(self.move_key.upper())
                )
            chat_toggle_keycode = 0
            if self.chat_toggle_key:
                chat_toggle_keycode = d.keysym_to_keycode(
                    XK.string_to_keysym(self.chat_toggle_key.upper())
                )
            # Grab passivo: os eventos das teclas nao chegam ao app/terminal
            # focado, eliminando os caracteres estranhos. Se um grab falhar,
            # a deteccao continua funcionando via event mask da root.
            for m in self._GRAB_MODS:
                request.GrabKey(
                    display=d.display, grab_window=root.id, owner_events=0,
                    modifiers=m, key=keycode,
                    pointer_mode=X.GrabModeAsync, keyboard_mode=X.GrabModeAsync,
                )
                if move_keycode:
                    request.GrabKey(
                        display=d.display, grab_window=root.id, owner_events=0,
                        modifiers=m, key=move_keycode,
                        pointer_mode=X.GrabModeAsync,
                        keyboard_mode=X.GrabModeAsync,
                    )
                if chat_toggle_keycode:
                    request.GrabKey(
                        display=d.display, grab_window=root.id, owner_events=0,
                        modifiers=m, key=chat_toggle_keycode,
                        pointer_mode=X.GrabModeAsync,
                        keyboard_mode=X.GrabModeAsync,
                    )
            root.change_attributes(
                event_mask=X.KeyPressMask | X.KeyReleaseMask
            )
            d.sync()
            self._keycode = keycode
            self._move_keycode = move_keycode
            self._chat_toggle_keycode = chat_toggle_keycode
            log_event("INFO",
                      f"Tecla {self.key.upper()} reservada para push-to-talk "
                      "(listener X11 ativo).")
            if move_keycode:
                log_event("INFO",
                          f"Tecla {self.move_key.upper()} move a personagem "
                          "entre os 4 quadrantes da tela.")
            if chat_toggle_keycode:
                log_event("INFO",
                          f"Tecla {self.chat_toggle_key.upper()} alterna "
                          "modo chat / modo so fala.")
            pending_release = 0.0
            pending_move = 0.0
            while not self._stop:
                while d.pending_events():
                    event = d.next_event()
                    now = time.time()
                    if event.type == X.KeyPress and event.detail == keycode:
                        # Um KeyPress logo apos um KeyRelease e o auto-repeat
                        # do X11 segurando a tecla: cancela o release pendente.
                        pending_release = 0.0
                        if not self._key_down:
                            self._key_down = True
                            self.pressed.emit()
                    elif event.type == X.KeyRelease and event.detail == keycode:
                        if self._key_down and not pending_release:
                            pending_release = now
                    elif (move_keycode and event.type == X.KeyPress
                          and event.detail == move_keycode):
                        pending_move = 0.0
                        if not self._move_down:
                            self._move_down = True
                            self.move_pressed.emit()
                    elif (move_keycode and event.type == X.KeyRelease
                          and event.detail == move_keycode):
                        if self._move_down and not pending_move:
                            pending_move = now
                    elif (chat_toggle_keycode and event.type == X.KeyPress
                          and event.detail == chat_toggle_keycode):
                        self.chat_toggle_pressed.emit()
                # So emite o release depois de garantir que nao ha outro
                # KeyPress em seguida (fim do auto-repeat / soltura real).
                if (pending_release
                        and (time.time() - pending_release) > self._RELEASE_DEBOUNCE):
                    pending_release = 0.0
                    self._key_down = False
                    self.released.emit()
                if (pending_move
                        and (time.time() - pending_move) > self._RELEASE_DEBOUNCE):
                    pending_move = 0.0
                    self._move_down = False
                time.sleep(0.02)
            return True
        except Exception as e:
            print(f"[PTT] Listener X11 indisponivel, usando pynput: {e}")
            return False
        finally:
            self._ungrab_x11(d)

    def _run_pynput(self):
        try:
            from pynput import keyboard
        except Exception as e:
            print(f"[PTT] pynput indisponivel: {e}")
            return False
        try:
            import time

            def target_key(k, target):
                if isinstance(k, keyboard.Key):
                    return k.name == target
                if isinstance(k, keyboard.KeyCode):
                    return k.char == target
                return False

            def on_press(k):
                if target_key(k, self.key):
                    self._pending_release = 0.0  # auto-repeat cancela release
                    if not self._key_down:
                        self._key_down = True
                        self.pressed.emit()
                elif self.move_key and target_key(k, self.move_key):
                    self._pending_move = 0.0
                    if not self._move_down:
                        self._move_down = True
                        self.move_pressed.emit()
                elif (self.chat_toggle_key
                      and target_key(k, self.chat_toggle_key)):
                    self.chat_toggle_pressed.emit()

            def on_release(k):
                if target_key(k, self.key):
                    if self._key_down and not self._pending_release:
                        self._pending_release = time.time()
                elif self.move_key and target_key(k, self.move_key):
                    if self._move_down and not self._pending_move:
                        self._pending_move = time.time()

            self._pending_release = 0.0
            self._pending_move = 0.0
            with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
                while not self._stop:
                    if (self._pending_release
                            and (time.time() - self._pending_release) > self._RELEASE_DEBOUNCE):
                        self._pending_release = 0.0
                        self._key_down = False
                        self.released.emit()
                    if (self._pending_move
                            and (time.time() - self._pending_move) > self._RELEASE_DEBOUNCE):
                        self._pending_move = 0.0
                        self._move_down = False
                    listener.join(0.05)
            return True
        except Exception as e:
            print(f"[PTT] Erro ao iniciar listener de tecla: {e}")
            return False

    def run(self):
        if self._run_x11():
            return
        if not self._run_pynput():
            log_event("WARNING",
                      "Push-to-talk desativado: nenhum listener de tecla "
                      "disponivel (X11/pynput).")

    def shutdown(self):
        self._stop = True
        self.wait(3000)


# A transcricao (parcial e final) e o preload do modelo de voz rodam em
# threads daemon (threading.Thread) com sinais da janela, para nunca travar
# a UI nem causar 'QThread: Destroyed while thread is still running'.

class CaptureNotification(QWidget):
    """Um popup moderno que aparece no canto superior esquerdo e desliza para baixo ao sumir."""
    def __init__(self, pil_image):
        super().__init__()
        # Removendo X11BypassWindowManagerHint por enquanto para ver se o gerenciador de janelas padrão resolve
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool
        )
        # Desativando transparência de fundo temporariamente para debug (garantir que vemos algo)
        # self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)
        
        self.container = QFrame()
        self.container.setStyleSheet("""
            QFrame {
                background-color: #141414;
                border: 2px solid #0078d4;
                border-radius: 12px;
            }
        """)
        container_layout = QVBoxLayout(self.container)
        container_layout.setSpacing(10)
        container_layout.setContentsMargins(15, 15, 15, 15)
        
        self.label = QLabel("📸 Tela Capturada")
        self.label.setStyleSheet("color: white; font-weight: bold; font-size: 14px; border: none; background: transparent;")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(self.label)
        
        # Converte PIL Image para QPixmap
        img_data = pil_image.convert("RGBA").tobytes("raw", "RGBA")
        qimg = QImage(img_data, pil_image.width, pil_image.height, QImage.Format.Format_RGBA8888)
        pixmap = QPixmap.fromImage(qimg)
        
        self.preview = QLabel()
        self.preview.setPixmap(pixmap.scaled(240, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.preview.setStyleSheet("border: 1px solid #444; border-radius: 6px; background: transparent;")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(self.preview)
        
        layout.addWidget(self.container)
        
        # Posicionamento inicial: Canto superior esquerdo
        self.adjustSize()
        self.target_x = 20
        self.target_y = 20
        self.move(self.target_x, self.target_y)
        
        log_event("INFO", f"Popup criado. Dimensões: {self.width()}x{self.height()} em ({self.x()}, {self.y()})")

        self.setWindowOpacity(1.0) # Forçando opacidade total para teste
        self.show()
        self.raise_()
        
        # Timer para iniciar a saída
        self.exit_timer = QTimer(self)
        self.exit_timer.setSingleShot(True)
        self.exit_timer.timeout.connect(self.start_exit_animation)
        self.exit_timer.start(3000) # 3 segundos

    def start_exit_animation(self):
        self.anim_group = QParallelAnimationGroup()
        
        self.slide_anim = QPropertyAnimation(self, b"pos")
        self.slide_anim.setDuration(1000)
        self.slide_anim.setStartValue(self.pos())
        self.slide_anim.setEndValue(QPoint(self.x(), self.y() + 100))
        self.slide_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self.fade_out_anim = QPropertyAnimation(self, b"windowOpacity")
        self.fade_out_anim.setDuration(1000)
        self.fade_out_anim.setStartValue(1.0)
        self.fade_out_anim.setEndValue(0.0)
        
        self.anim_group.addAnimation(self.slide_anim)
        self.anim_group.addAnimation(self.fade_out_anim)
        self.anim_group.finished.connect(self.close)
        self.anim_group.start()

class StatusLabel(QLabel):
    def __init__(self):
        super().__init__("🦅 Áquila esta pensando")
        self.setStyleSheet("color: #ffaa00; font-style: italic; margin-left: 10px; font-weight: bold;")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(500)
        self.counter = 0
        self.elapsed = 0
        self.state = "processing"
        self.statuses = [
            (0, "pensando"),
            (3, "processando informacoes"),
            (8, "consultando base de conhecimento"),
            (15, "analisando dados"),
            (25, "executando comandos"),
            (40, "compilando resposta"),
            (60, "quase la"),
            (90, "finalizando"),
        ]

    def _current_status(self):
        status = self.statuses[0][1]
        for threshold, label in self.statuses:
            if self.elapsed >= threshold:
                status = label
        return status

    def set_state(self, state):
        self.state = state
        if state == "speaking":
            self.setStyleSheet("color: #00d4ff; font-style: italic; margin-left: 10px; font-weight: bold;")
        elif state == "processing":
            self.setStyleSheet("color: #ffaa00; font-style: italic; margin-left: 10px; font-weight: bold;")

    def animate(self):
        self.counter += 1
        if self.counter % 2 == 0:
            self.elapsed += 1
        dots = "." * (self.counter % 4)
        if self.state == "speaking":
            self.setText(f"🦅 Áquila esta falando{dots}")
        elif self.state == "processing":
            status = self._current_status()
            self.setText(f"🦅 Áquila esta {status}{dots}")
        else:
            self.setText(f"{self.state}{dots}")

class AquilaWorker(QThread):
    finished_signal = pyqtSignal(str)
    text_received_signal = pyqtSignal(str)
    speech_started_signal = pyqtSignal()
    subtitle_signal = pyqtSignal(list, str)

    def __init__(self, brain, vision, voice, question):
        super().__init__()
        self.brain = brain
        self.vision = vision
        self.voice = voice
        self.question = question
        self._is_running = True

    def stop(self):
        self._is_running = False
        self.voice.stop()

    def run(self):
        # Este método será substituído dinamicamente no main.py
        pass

class ActionLog:
    def __init__(self, path=os.path.expanduser("~/.aquila_action_log.json")):
        self.path = path
        self.actions = []
        self._load()

    def _load(self):
        import json
        try:
            with open(self.path) as f:
                self.actions = json.load(f)
        except:
            self.actions = []

    def _save(self):
        import json
        try:
            with open(self.path, "w") as f:
                json.dump(self.actions[-100:], f, indent=2)
        except:
            pass

    def add(self, action_type, detail, result=None):
        self.actions.append({
            "timestamp": datetime.now().isoformat(),
            "type": action_type,
            "detail": detail,
            "result": result
        })
        self._save()

    def last(self, n=5):
        return self.actions[-n:]

    def undo_last(self):
        if self.actions:
            last = self.actions.pop()
            self._save()
            return last
        return None

class AquilaChat(QMainWindow):
    # Sinais emitidos por threads de fundo (STT, push-to-talk e apresentacao)
    # ptt_final_done: (texto, geracao, status) onde status e
    # 'ok' | 'unknown' | 'request' | 'error' para mensagens amigaveis.
    ptt_final_done = pyqtSignal(str, int, str)
    welcome_speech_started = pyqtSignal(list, str)
    welcome_finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        print_banner()
        log_event("INFO", "Inicializando módulos de hardware e software...")
        self.init_modules()
        self.initUI()
        self._show_welcome()
        QTimer.singleShot(1500, self._start_welcome)
        QTimer.singleShot(2000, self._check_updates)
        log_event("SUCCESS", "Áquila IA está pronta e aguardando comandos.")

    def init_modules(self):
        # Redirect stderr to devnull to suppress persistent library noise during init
        import contextlib
        with contextlib.redirect_stderr(open(os.devnull, 'w')):
            self.voice = AquilaVoice()
            self.vision = AquilaVision()
            self.brain = AquilaBrain()
            
            if not os.path.exists("docs"):
                os.makedirs("docs")
            log_event("INFO", "Carregando base de conhecimento (RAG)...")
            self.brain.index_documents("docs")

    def _setup_hotkey(self, enable=True):
        self._hotkey_enabled = enable
        self._shortcut.setEnabled(enable)
        self.tray_hotkey.setChecked(enable)
        if enable:
            log_event("INFO", "Hotkey Ctrl+Shift+A ativada (funciona com a janela focada).")
        else:
            log_event("INFO", "Hotkey desativada.")

    def _check_updates(self):
        try:
            from auto_update import check_for_updates
            result = check_for_updates(timeout=3)
            if result.get("available"):
                msg = f"Nova versao **{result['version']}** disponivel! Baixe em: {result['url']}"
                html = markdown.markdown(msg, extensions=['extra'])
                styled = f"""<div style="margin-bottom: 15px; background: rgba(255,170,0,0.15); border-left: 3px solid #ffaa00; padding: 8px; border-radius: 6px;"><b style="color: #ffaa00;">Atualizacao:</b><div style="margin-top: 4px;">{html}</div></div>"""
                self.chat_display.append(styled)
            elif result.get("error"):
                log_event("INFO", "Nao foi possivel verificar atualizacoes.")
        except Exception as e:
            log_event("INFO", f"Auto-update check: {e}")

    def _setup_autostart(self, enable=True):
        autostart_dir = os.path.expanduser("~/.config/autostart")
        desktop_file = os.path.join(autostart_dir, "aquila.desktop")
        if enable:
            os.makedirs(autostart_dir, exist_ok=True)
            script_path = os.path.abspath(sys.argv[0])
            with open(desktop_file, "w") as f:
                f.write(f"""[Desktop Entry]
Type=Application
Name=Áquila IA
Exec=python3 {script_path}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
""")
            log_event("SUCCESS", "Áquila configurada para iniciar com o sistema.")
        else:
            try:
                os.remove(desktop_file)
                log_event("INFO", "Auto-início removido.")
            except:
                pass

    def _show_welcome(self):
        """Mostra a apresentacao da Aquila no chat (em texto, para ler junto)."""
        import html as htmlmod
        safe = htmlmod.escape(WELCOME_TEXT).replace("\n", "<br>")
        styled = f"""<div style="margin-bottom: 15px;"><b style="color: #0078d4;">🦅 Áquila:</b><div style="margin-top: 4px;">{safe}</div></div>"""
        self.chat_display.append(styled)

    def _start_welcome(self):
        """Fala a apresentacao de voz (audio pre-gerado em cache na 1a vez)."""
        if self._text_only_mode or self._ptt_recording:
            return
        subtitle = AquilaVoice.clean_text(WELCOME_TEXT)
        cache = os.path.expanduser("~/.cache/aquila/welcome.mp3")

        def on_play(word_timings):
            self.welcome_speech_started.emit(word_timings, subtitle)

        def run():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(
                    self.voice.speak(WELCOME_TEXT, on_start=on_play, cache_path=cache)
                )
            except Exception as e:
                log_event("WARNING", f"Apresentacao de voz: {e}")
            finally:
                self.welcome_finished.emit()

        threading.Thread(target=run, daemon=True).start()

    def _on_welcome_speech_started(self, timings, subtitle):
        if self._ptt_recording:
            self.voice.stop()
            return
        self.character.set_speaking()
        self.character.show_subtitles(timings, subtitle)

    def _on_welcome_finished(self):
        if not self._ptt_recording:
            self.character.set_idle()

    def initUI(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.setMinimumSize(250, 300)
        self.resize(300, 450)
        self.update_position()

        self.central_widget = QWidget()
        self.central_widget.setObjectName("MainWidget")
        self.central_widget.setStyleSheet("""
            #MainWidget {
                background-color: rgba(30, 30, 30, 180);
                border-radius: 20px;
                border: 1px solid rgba(0, 120, 212, 100);
            }
        """)
        self.setCentralWidget(self.central_widget)
        
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(5)

        self.title_bar = QWidget()
        self.title_bar.setFixedHeight(35)
        self.title_bar.setStyleSheet("background: transparent; border: none;")
        self.title_layout = QHBoxLayout(self.title_bar)
        self.title_layout.setContentsMargins(10, 0, 10, 0)
        
        self.title_label = QLabel("ÁQUILA IA")
        self.title_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color: #0078d4; border: none;")
        
        # Botão de Parar (Stop)
        self.stop_btn = QPushButton("■")
        self.stop_btn.setFixedSize(25, 25)
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.setToolTip("Parar resposta atual")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15);
                color: #ddd;
                border: none;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: rgba(255, 170, 0, 80);
                color: white;
            }
        """)
        self.stop_btn.clicked.connect(self.stop_process)
        self.stop_btn.hide() # Escondido por padrão

        # Botão de Maximizar/Tela Cheia
        self.maximize_btn = QPushButton("▢")
        self.maximize_btn.setFixedSize(25, 25)
        self.maximize_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.maximize_btn.setToolTip("Alternar Tela Cheia")
        self.maximize_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15);
                color: #ddd;
                border: none;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: rgba(0, 120, 212, 80);
                color: white;
            }
        """)
        self.maximize_btn.clicked.connect(self.toggle_fullscreen)

        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(25, 25)
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 15);
                color: #ddd;
                border: none;
                border-radius: 5px;
                font-size: 18px;
            }
            QPushButton:hover {
                background-color: rgba(255, 95, 86, 80);
                color: white;
            }
        """)
        self.close_btn.clicked.connect(self.exit_app)

        self.title_layout.addWidget(self.title_label)
        self.title_layout.addStretch()
        self.title_layout.addWidget(self.stop_btn)
        self.title_layout.addSpacing(5)
        self.title_layout.addWidget(self.maximize_btn)
        self.title_layout.addSpacing(5)
        self.title_layout.addWidget(self.close_btn)
        
        self.main_layout.addWidget(self.title_bar)
        
        self.chat_container = QWidget()
        self.chat_container.setStyleSheet("background: transparent; border: none;")
        self.chat_layout = QVBoxLayout(self.chat_container)
        
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("""
            QTextEdit {
                border: none; 
                background-color: rgba(0, 0, 0, 60); 
                border-radius: 10px;
                font-size: 13px; 
                color: #eee;
                padding: 5px;
            }
        """)
        self.chat_display.document().setDefaultStyleSheet("""
            p { margin-top: 0px; margin-bottom: 10px; }
            code { background-color: rgba(255,255,255,0.1); padding: 2px 4px; border-radius: 4px; font-family: monospace; }
            pre { background-color: rgba(0,0,0,0.3); padding: 10px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1); }
            ul, ol { margin-left: 20px; margin-top: 5px; margin-bottom: 5px; }
            li { margin-bottom: 4px; }
            strong { color: #0078d4; }
        """)
        self.chat_layout.addWidget(self.chat_display)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Escreva aqui...")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 20);
                border: 1px solid rgba(255, 255, 255, 30);
                padding: 10px;
                border-radius: 10px;
                color: white;
            }
            QLineEdit:focus {
                border: 1px solid rgba(0, 120, 212, 180);
                background-color: rgba(255, 255, 255, 30);
            }
        """)
        self.input_field.returnPressed.connect(self.send_message)
        self.chat_layout.addWidget(self.input_field)

        self.main_layout.addWidget(self.chat_container)

        self.welcome_speech_started.connect(self._on_welcome_speech_started)
        self.welcome_finished.connect(self._on_welcome_finished)

        self._init_tray()
        self.character = CharacterWidget()
        self.character.show()
        self._sync_quadrant_menu()
        self._text_only_mode = False
        self._chat_visible = True
        self._action_log = ActionLog()

        self.setMouseTracking(True)
        self.central_widget.setMouseTracking(True)
        self._dragging = False
        self._resizing_edge = None
        self._drag_pos = None

        self._shortcut = QShortcut(QKeySequence("Ctrl+Shift+A"), self)
        self._shortcut.activated.connect(self._toggle_visibility)
        self._shortcut.setEnabled(False)
        self._hotkey_enabled = False

        self._ptt_recording = False
        self._recorder = AudioRecorder()
        self._stt = AquilaSTT()
        self.ptt_final_done.connect(self._on_final_transcript)
        self._last_spoken = False
        self._ptt_gen = 0
        self._ptt_listener = HotkeyListener()
        self._ptt_listener.pressed.connect(self._on_ptt_pressed)
        self._ptt_listener.released.connect(self._on_ptt_released)
        self._ptt_listener.move_pressed.connect(self._cycle_quadrant)
        self._ptt_listener.chat_toggle_pressed.connect(self._toggle_chat_mode)
        self._ptt_listener.start()
        self._ptt_max_timer = QTimer(self)
        self._ptt_max_timer.setSingleShot(True)
        self._ptt_max_timer.setInterval(20000)
        self._ptt_max_timer.timeout.connect(self._on_ptt_timeout)
        if self._stt.is_ready():
            log_event("INFO", "Reconhecimento de voz: Google Speech (sem modelo local).")
        else:
            log_event("ERROR",
                      f"STT indisponivel: {self._stt._load_error}.\n"
                      "Instale com: pip install SpeechRecognition sounddevice")
        log_event("INFO", f"Push-to-talk ativo. Segure a tecla [{PTT_HOTKEY.upper()}] para falar.")

    def _on_ptt_pressed(self):
        if self._ptt_recording:
            return
        if self.voice.is_speaking:
            self.voice.stop()  # interrompe a apresentacao de voz, se houver
        self._ptt_gen += 1
        self._ptt_recording = True
        self._recorder.start()
        self.character.set_listening()
        self.update()  # assegura redraw do widget
        self._ptt_max_timer.start()

    def _on_ptt_released(self):
        if not self._ptt_recording:
            return
        self._ptt_recording = False
        self._ptt_max_timer.stop()
        self._recorder.stop()
        self.character.hide_listening()

        if not self._recorder.has_audio():
            return
        if not self._stt.is_ready():
            self.character.show_transient_message(
                "Reconhecimento de voz indisponivel. Instale: "
                "pip install SpeechRecognition sounddevice"
            )
            return
        gen = self._ptt_gen

        def work():
            text = ""
            status = "ok"
            audio = self._recorder.get_audio()
            if len(audio) < self._recorder.sample_rate * 0.3 \
                    or self._recorder.rms() < 0.005:
                # Evita gastar uma requisicao do Google com silencio.
                self.ptt_final_done.emit("", gen, "silence")
                return
            try:
                text = self._stt.transcribe(audio)
            except UnknownValueError:
                status = "unknown"  # Google nao entendeu o audio
            except RequestError as e:
                log_event("ERROR", f"Google STT: {e}")
                status = "request"  # rede/quota indisponivel
            except Exception as e:
                log_event("ERROR", f"Falha na transcricao: {e}")
                status = "error"
            self.ptt_final_done.emit(text, gen, status)

        threading.Thread(target=work, daemon=True).start()

    def _on_ptt_timeout(self):
        log_event("WARNING", "Gravacao interrompida (tempo maximo atingido).")
        self._on_ptt_released()

    def _on_final_transcript(self, text, gen, status):
        if gen != self._ptt_gen:
            return  # resultado de uma gravacao antiga; ignora
        if status == "ok" and text:
            self._submit_text(text, spoken=True)
            return
        if status == "request":
            self.character.show_transient_message(
                "Nao consegui falar com o Google. Verifique sua internet e tente de novo."
            )
            return
        if status == "error":
            self.character.show_transient_message(
                "Erro ao transcrever o audio. Tente de novo."
            )
            return
        if status == "silence":
            self.character.show_transient_message(
                "Nao ouvi sua voz. Verifique o microfone."
            )
            return
        dur = self._recorder.duration()
        rms = self._recorder.rms()
        log_event("WARNING", f"Sem transcricao ({dur:.1f}s de audio, RMS {rms:.4f}).")
        if rms < 0.005 or dur < 0.3:
            self.character.show_transient_message(
                "Nao ouvi sua voz. Verifique o microfone."
            )
        else:
            self.character.show_transient_message(
                "Nao entendi o que voce falou. Tente de novo."
            )

    def _set_quadrant(self, n):
        self.character.set_quadrant(n)
        self._sync_quadrant_menu()
        self._notify_quadrant_move(n)

    def _cycle_quadrant(self):
        n = self.character.next_quadrant()
        self._sync_quadrant_menu()
        self._notify_quadrant_move(n)

    def _notify_quadrant_move(self, n):
        log_event("INFO",
                  f"Personagem movida para o "
                  f"{CharacterWidget.QUADRANT_NAMES[n]}.")
        # Nao substitui as legendas de fala (karaoke) caso a Aquila esteja
        # falando no momento da mudanca de quadrante.
        if not self.character.is_subtitling():
            self.character.show_transient_message(
                f"Áquila movida para o {CharacterWidget.QUADRANT_NAMES[n]}."
            )

    def _sync_quadrant_menu(self):
        if not hasattr(self, '_quadrant_actions'):
            return
        cur = self.character.quadrant
        for i, act in enumerate(self._quadrant_actions):
            act.setChecked(i == cur)

    def _init_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        icon = QIcon.fromTheme("dialog-information")
        if icon.isNull():
            pix = QPixmap(32, 32)
            pix.fill(QColor(0, 120, 212))
            icon = QIcon(pix)
        self.tray_icon.setIcon(icon)
        self.tray_icon.setToolTip("Áquila IA")

        tray_menu = QMenu()
        show_action = QAction("Mostrar/Esconder", self)
        show_action.triggered.connect(self._toggle_visibility)
        tray_menu.addAction(show_action)

        self.tray_text_only = QAction("Modo só texto", self)
        self.tray_text_only.setCheckable(True)
        self.tray_text_only.triggered.connect(self._toggle_text_only)
        tray_menu.addAction(self.tray_text_only)

        self.tray_chat_mode = QAction("Modo chat (F3)", self)
        self.tray_chat_mode.setCheckable(True)
        self.tray_chat_mode.setChecked(True)
        self.tray_chat_mode.triggered.connect(self._toggle_chat_mode)
        tray_menu.addAction(self.tray_chat_mode)

        self.tray_autostart = QAction("Iniciar com o sistema", self)
        self.tray_autostart.setCheckable(True)
        exists = os.path.exists(os.path.expanduser("~/.config/autostart/aquila.desktop"))
        self.tray_autostart.setChecked(exists)
        self.tray_autostart.triggered.connect(self._toggle_autostart)
        tray_menu.addAction(self.tray_autostart)

        self.tray_hotkey = QAction("Hotkey Ctrl+Shift+A (janela focada)", self)
        self.tray_hotkey.setCheckable(True)
        self.tray_hotkey.setChecked(False)
        self.tray_hotkey.triggered.connect(self._setup_hotkey)
        tray_menu.addAction(self.tray_hotkey)

        # Posicao da personagem: os 4 quadrantes da tela
        self.quadrant_menu = QMenu("Posição da personagem", self)
        self._quadrant_actions = []
        for i, name in enumerate(CharacterWidget.QUADRANT_NAMES):
            act = QAction(name, self)
            act.setCheckable(True)
            act.triggered.connect(lambda checked, n=i: self._set_quadrant(n))
            self.quadrant_menu.addAction(act)
            self._quadrant_actions.append(act)
        tray_menu.addMenu(self.quadrant_menu)

        tray_menu.addSeparator()

        quit_action = QAction("Sair", self)
        quit_action.triggered.connect(self.exit_app)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

    def _toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()

    def _toggle_text_only(self, checked=None):
        if checked is not None:
            self._text_only_mode = checked
        else:
            self._text_only_mode = not self._text_only_mode
        self.tray_text_only.setChecked(self._text_only_mode)
        log_event("INFO", f"Modo texto: {'ativado' if self._text_only_mode else 'desativado'}")

    def _toggle_chat_mode(self):
        """Alterna entre modo chat (janela visivel) e modo so fala (so personagem)."""
        self._chat_visible = not self._chat_visible
        if self._chat_visible:
            self.chat_container.show()
            self.input_field.show()
            self.input_field.setFocus()
            self.show()
            self.raise_()
            log_event("INFO", "Modo chat ativado (janela visivel).")
        else:
            self.chat_container.hide()
            self.input_field.hide()
            self.hide()
            log_event("INFO", "Modo so fala ativado (chat escondido).")
        if hasattr(self, 'tray_chat_mode'):
            self.tray_chat_mode.setChecked(self._chat_visible)

    def _toggle_autostart(self, checked):
        self._setup_autostart(checked)
        self.tray_autostart.setChecked(checked)

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._toggle_visibility()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.character.hide()
        self.tray_icon.showMessage(
            "Áquila IA",
            "A Áquila continua rodando na bandeja.",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

    def toggle_fullscreen(self):
        if self.isMaximized():
            self.showNormal()
            self.maximize_btn.setText("▢")
            self.central_widget.setStyleSheet(self.central_widget.styleSheet().replace("border-radius: 0px;", "border-radius: 20px;"))
        else:
            self.showMaximized()
            self.maximize_btn.setText("❐")
            self.central_widget.setStyleSheet(self.central_widget.styleSheet().replace("border-radius: 20px;", "border-radius: 0px;"))

    def exit_app(self):
        log_event("INFO", "Encerrando sistema...")
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.stop()
        try:
            self.tray_icon.hide()
        except:
            pass
        try:
            if self._ptt_recording:
                self._recorder.stop()
            self._ptt_listener.shutdown()
        except Exception:
            pass
        self.character.close()
        try:
            sys.stdout.flush()
        except Exception:
            pass
        # Encerra o processo direto: evita o abort do Qt
        # ("QThread: Destroyed while thread is still running") quando alguma
        # thread de fundo ainda esta ativa no momento da saida (ex.: download
        # do modelo de voz, resposta do cerebro em andamento).
        os._exit(0)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position()
            if self.title_bar.underMouse():
                self._dragging = True
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            elif pos.x() > self.width() - 20 and pos.y() > self.height() - 20:
                self._resizing_edge = "BR"
            elif pos.x() < 20 and pos.y() > self.height() - 20:
                self._resizing_edge = "BL"
                self._drag_start_pos = event.globalPosition().toPoint()
                self._drag_start_geo = self.geometry()

    def mouseMoveEvent(self, event):
        pos = event.position()
        if self._dragging:
            if self.isMaximized():
                self.toggle_fullscreen()
                # Ajustar drag_pos para que o mouse continue no lugar certo
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.move((event.globalPosition().toPoint() - self._drag_pos))
        elif self._resizing_edge == "BR":
            new_width = max(self.minimumWidth(), int(pos.x()))
            new_height = max(self.minimumHeight(), int(pos.y()))
            self.resize(new_width, new_height)
        elif self._resizing_edge == "BL":
            delta = event.globalPosition().toPoint() - self._drag_start_pos
            new_width = max(self.minimumWidth(), self._drag_start_geo.width() - delta.x())
            new_height = max(self.minimumHeight(), self._drag_start_geo.height() + delta.y())

            # Ajustar X apenas se a largura mudar (não atingiu o mínimo)
            actual_delta_x = self._drag_start_geo.width() - new_width
            new_x = self._drag_start_geo.x() + actual_delta_x

            self.setGeometry(new_x, self._drag_start_geo.y(), new_width, new_height)

        # Update cursor shape based on position
        if (pos.x() > self.width() - 20 and pos.y() > self.height() - 20):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif (pos.x() < 20 and pos.y() > self.height() - 20):
            self.setCursor(Qt.CursorShape.SizeBDiagCursor)
        elif self.title_bar.underMouse():
            self.setCursor(Qt.CursorShape.SizeAllCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def mouseReleaseEvent(self, event):
        self._dragging = False
        self._resizing_edge = None

    def update_position(self):
        screen = QApplication.primaryScreen().geometry()
        x = screen.width() - self.width() - 20
        y = screen.height() - self.height() - 60
        self.move(x, y)

    def stop_process(self):
        if hasattr(self, 'worker') and self.worker.isRunning():
            log_event("WARNING", "Solicitando interrupção do processo...")
            self.worker.stop()
            # Chama on_response_finished para limpar UI e reativar input
            self.on_response_finished("Processo interrompido.")

    def send_message(self):
        text = self.input_field.text().strip()
        if text:
            self.input_field.clear()
            self._submit_text(text, spoken=False)

    def _submit_text(self, text, spoken=False):
        if text:
            user_msg = f"""
            <div style="margin-bottom: 10px;">
                <b style="color: #00d4ff;">👤 Você:</b>
                <div style="margin-top: 4px;">{text}</div>
            </div>
            """
            self.chat_display.append(user_msg)

            self.input_field.setEnabled(False)

            # Adiciona animação de status
            self.status_widget = StatusLabel()
            self.chat_layout.insertWidget(self.chat_layout.count() - 1, self.status_widget)

            self.stop_btn.show()

            # Callback customizado para incluir o popup de prévia
            def capture_with_preview():
                img = self.vision.capture_screen()
                
                # Usar invokeMethod para criar a notificação na thread principal da UI
                QMetaObject.invokeMethod(self, "_show_notification", 
                                        Qt.ConnectionType.QueuedConnection,
                                        # Passamos a imagem como argumento através de uma lambda ou método auxiliar
                                        # Mas como QMetaObject.invokeMethod com argumentos é complexo em Python,
                                        # vamos apenas salvar a imagem e chamar o método
                                        )
                self._last_img = img # Salva para o método acessar
                
                # Prepara o base64 para o cérebro
                img.thumbnail((1024, 1024))
                buffered = io.BytesIO()
                img.save(buffered, format="JPEG", quality=85)
                return base64.b64encode(buffered.getvalue()).decode('utf-8')

            if self.voice.is_speaking:
                self.voice.stop()  # para a apresentacao de voz antes de responder

            self._last_spoken = spoken
            self.worker = AquilaWorker(self.brain, self.vision, self.voice, text)
            # Atualizar a chamada no worker para suportar o flash
            self.worker.run = lambda: self.worker_run_override(self.worker, capture_with_preview)

            self.worker.text_received_signal.connect(self.on_text_received)
            self.worker.speech_started_signal.connect(self.on_speech_started)
            self.worker.subtitle_signal.connect(self.on_subtitle_timings)
            self.worker.finished_signal.connect(self.on_response_finished)
            self.worker.start()
            self._action_log.add("pergunta", text)

    @pyqtSlot()
    def _show_notification(self):
        if hasattr(self, '_last_img'):
            self.notification = CaptureNotification(self._last_img)

    def _needs_vision(self, question):
        q = question.lower()
        keywords = [
            "tela", "print", "screenshot", "captura", "monitor", "display",
            "ver", "olhar", "mostrar", "exibir", "aparece", "aparecer",
            "janela", "botao", "icone", "menu", "interface", "navegador",
            "abrir", "explorer", "firefox", "chrome", "terminal", "arquivo",
            "erro", "pop.up", "notificacao", "imagem", "foto", "fundo",
            "papel de parede", "area de trabalho", "desktop",
            "atalho", "pasta", "downloads", "documentos",
        ]
        return any(k in q for k in keywords)

    def worker_run_override(self, worker, flash_callback):
        if not worker._is_running: return
        log_event("INFO", f"Processando: '{worker.question}'")

        needs_vision = self._needs_vision(worker.question)
        screen_text = ""
        if needs_vision:
            log_event("INFO", "Capturando tela para contexto visual...")
            screen_text = worker.vision.get_text_from_screen()
        else:
            log_event("INFO", "Comando nao requer contexto visual.")

        response = worker.brain.ask(
            worker.question,
            screen_context=screen_text,
            vision_callback=flash_callback if needs_vision else None,
            spoken=self._last_spoken
        )

        if not worker._is_running: return
        
        # Primeiro emite o texto para a interface
        worker.text_received_signal.emit(response)
        
        if not self._text_only_mode:
            subtitle_text = AquilaVoice.clean_text(response)
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            def on_play(word_timings):
                worker.speech_started_signal.emit()
                worker.subtitle_signal.emit(word_timings, subtitle_text)
            try:
                loop.run_until_complete(worker.voice.speak(response, on_start=on_play))
            except Exception as e:
                log_event("ERROR", f"Erro na fala: {e}")
                worker.subtitle_signal.emit([], "")

        if worker._is_running:
            worker.finished_signal.emit(response)

    def on_text_received(self, response):
        # Limpa espaços em branco extras
        response = response.strip()
        
        # Converte Markdown para HTML
        html_response = markdown.markdown(response, extensions=['extra', 'codehilite'])

        # HTML estruturado de forma mais limpa
        styled_html = f"""
        <div style="margin-bottom: 15px;">
            <b style="color: #0078d4;">🦅 Áquila:</b>
            <div style="margin-top: 4px;">
                {html_response}
            </div>
        </div>
        """

        self.chat_display.append(styled_html)

    def on_speech_started(self):
        if hasattr(self, 'status_widget'):
            self.status_widget.set_state("speaking")
        self.character.set_speaking()

    def on_subtitle_timings(self, timings, original_text):
        self.character.show_subtitles(timings, original_text)

    def on_response_finished(self, response):
        # Remove animação de status
        if hasattr(self, 'status_widget'):
            self.status_widget.deleteLater()
            del self.status_widget

        self.character.set_idle()
        self.input_field.setEnabled(True)
        self.input_field.setFocus()
        self.stop_btn.hide()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    chat = AquilaChat()
    chat.show()
    sys.exit(app.exec())
