import sys
import os
import asyncio
import threading
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QTextEdit, QLineEdit, QPushButton, QHBoxLayout, QLabel)
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QThread, QPoint
from PyQt6.QtGui import QFont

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
    info_table.add_row("Versão", "1.0.0-PROTOTYPE")
    info_table.add_row("Modelo IA", "glm-5.1:cloud (Ollama)")
    info_table.add_row("Desenvolvedor", "Patrick Vagetti")
    info_table.add_row("Ambiente", "Linux (Ubuntu 22.04)")

    console.print(Align.center(banner))
    console.print(Align.center(Panel(info_table, title="[bold white]SISTEMA INICIALIZADO[/]", border_style="blue", expand=False)))
    console.print("\n")

def log_event(level, message, data=None):
    time_str = datetime.now().strftime("%H:%M:%S")
    color = "blue"
    if level == "INFO": color = "cyan"
    elif level == "SUCCESS": color = "green"
    elif level == "WARNING": color = "yellow"
    elif level == "ERROR": color = "red"
    elif level == "BRAIN": color = "magenta"
    
    msg = Text()
    msg.append(f"[{time_str}] ", style="dim")
    msg.append(f" {level:7} ", style=f"bold white on {color}")
    msg.append(f" {message}")
    
    if data:
        console.print(msg)
        console.print(Panel(str(data), border_style=color, padding=(0, 2)))
    else:
        console.print(msg)

# Importando nossos módulos
from voice import AquilaVoice
from vision import AquilaVision
from brain import AquilaBrain

class AquilaWorker(QThread):
    finished_signal = pyqtSignal(str)
    
    def __init__(self, brain, vision, voice, question):
        super().__init__()
        self.brain = brain
        self.vision = vision
        self.voice = voice
        self.question = question

    def run(self):
        log_event("INFO", f"Iniciando processamento para: '{self.question}'")
        
        # 1. Ver a tela (OCR)
        log_event("INFO", "Capturando e processando tela (OCR)...")
        screen_text = self.vision.get_text_from_screen()
        if screen_text:
            log_event("SUCCESS", f"Texto capturado ({len(screen_text)} caracteres)")
        else:
            log_event("WARNING", "Nenhum texto detectado na tela.")
        
        # 2. Pensar (Ollama + RAG)
        log_event("BRAIN", "Consultando cérebro (Ollama + RAG)...")
        response = self.brain.ask(self.question, screen_context=screen_text)
        log_event("SUCCESS", "Resposta gerada pela IA.")
        
        # 3. Falar (TTS)
        log_event("INFO", "Sintetizando voz (TTS)...")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.voice.speak(response))
        log_event("SUCCESS", "Áudio reproduzido.")
        
        self.finished_signal.emit(response)

class AquilaChat(QMainWindow):
    def __init__(self):
        super().__init__()
        print_banner()
        log_event("INFO", "Inicializando módulos de hardware e software...")
        self.init_modules()
        self.initUI()
        log_event("SUCCESS", "Áquila IA está pronta e aguardando comandos.")

    def init_modules(self):
        self.voice = AquilaVoice()
        self.vision = AquilaVision()
        self.brain = AquilaBrain(model="glm-5.1:cloud")
        
        if not os.path.exists("docs"):
            os.makedirs("docs")
        log_event("INFO", "Carregando base de conhecimento (RAG)...")
        self.brain.index_documents("docs")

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
                background-color: rgba(30, 30, 30, 245);
                border-radius: 12px;
                border: 1px solid #0078d4;
                color: white;
            }
        """)
        self.setCentralWidget(self.central_widget)
        
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(5, 5, 5, 5)
        self.main_layout.setSpacing(0)

        self.title_bar = QWidget()
        self.title_bar.setFixedHeight(35)
        self.title_bar.setStyleSheet("background: transparent; border: none;")
        self.title_layout = QHBoxLayout(self.title_bar)
        self.title_layout.setContentsMargins(10, 0, 10, 0)
        
        self.title_label = QLabel("ÁQUILA IA")
        self.title_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color: #0078d4; border: none;")
        
        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(25, 25)
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #888;
                border: none;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                color: #ff5f56;
            }
        """)
        self.close_btn.clicked.connect(self.close)

        self.title_layout.addWidget(self.title_label)
        self.title_layout.addStretch()
        self.title_layout.addWidget(self.close_btn)
        
        self.main_layout.addWidget(self.title_bar)
        
        self.chat_container = QWidget()
        self.chat_container.setStyleSheet("background: transparent; border: none;")
        self.chat_layout = QVBoxLayout(self.chat_container)
        
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("border: none; background: transparent; font-size: 13px; color: #ddd;")
        self.chat_layout.addWidget(self.chat_display)
        
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Escreva aqui...")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: #2a2a2a;
                border: 1px solid #444;
                padding: 10px;
                border-radius: 8px;
                color: white;
            }
            QLineEdit:focus {
                border: 1px solid #0078d4;
            }
        """)
        self.input_field.returnPressed.connect(self.send_message)
        self.chat_layout.addWidget(self.input_field)
        
        self.main_layout.addWidget(self.chat_container)

        self.chat_display.append("<b>Áquila:</b> Olá! Como posso ajudar?")

        self._dragging = False
        self._resizing_edge = None
        self._drag_pos = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position()
            if self.title_bar.underMouse():
                self._dragging = True
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            elif pos.x() > self.width() - 15 and pos.y() > self.height() - 15:
                self._resizing_edge = "BR"
            elif pos.x() < 15 and pos.y() > self.height() - 15:
                self._resizing_edge = "BL"

    def mouseMoveEvent(self, event):
        pos = event.position()
        if self._dragging:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
        elif self._resizing_edge == "BR":
            new_size = pos.toPoint()
            self.resize(max(self.minimumWidth(), new_size.x()), max(self.minimumHeight(), new_size.y()))
        elif self._resizing_edge == "BL":
            diff = pos.x()
            new_width = self.width() - diff
            if new_width > self.minimumWidth():
                old_pos = self.pos()
                self.move(old_pos.x() + diff, old_pos.y())
                self.resize(new_width, max(self.minimumHeight(), pos.y()))

        if (pos.x() > self.width() - 15 and pos.y() > self.height() - 15):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif (pos.x() < 15 and pos.y() > self.height() - 15):
            self.setCursor(Qt.CursorShape.SizeBDiagCursor)
        elif self.title_bar.underMouse():
            self.setCursor(Qt.CursorShape.SizeAllCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def mouseReleaseEvent(self, event):
        self._dragging = False
        self._resizing_edge = None

    def update_position(self):
        screen = QApplication.primaryScreen().availableGeometry()
        x = screen.width() - self.width() - 30
        y = screen.height() - self.height() - 30
        self.setGeometry(x, y, self.width(), self.height())

    def send_message(self):
        text = self.input_field.text().strip()
        if text:
            self.chat_display.append(f"<br><b>Você:</b> {text}")
            self.input_field.clear()
            self.input_field.setEnabled(False)
            self.chat_display.append(f"<i>Áquila pensando...</i>")
            
            self.worker = AquilaWorker(self.brain, self.vision, self.voice, text)
            self.worker.finished_signal.connect(self.on_response)
            self.worker.start()

    def on_response(self, response):
        self.chat_display.append(f"<b>Áquila:</b> {response}")
        self.input_field.setEnabled(True)
        self.input_field.setFocus()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    chat = AquilaChat()
    chat.show()
    sys.exit(app.exec())
