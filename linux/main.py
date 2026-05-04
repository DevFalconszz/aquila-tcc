import sys
import os
import asyncio
import threading
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QTextEdit, QLineEdit, QPushButton, QHBoxLayout, QLabel)
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QThread
from PyQt6.QtGui import QFont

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
        # 1. Ver a tela (OCR)
        screen_text = self.vision.get_text_from_screen()
        
        # 2. Pensar (Ollama + RAG)
        response = self.brain.ask(self.question, screen_context=screen_text)
        
        # 3. Falar (TTS)
        # Executa o loop asíncrono para a voz
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.voice.speak(response))
        
        self.finished_signal.emit(response)

class AquilaChat(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_modules()
        self.initUI()

    def init_modules(self):
        self.voice = AquilaVoice()
        self.vision = AquilaVision()
        self.brain = AquilaBrain(model="llama3") # Altere para o modelo que tiver no Ollama
        
        # Indexa documentos iniciais
        if not os.path.exists("docs"):
            os.makedirs("docs")
        self.brain.index_documents("docs")

    def initUI(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.width = 380
        self.height = 550
        self.update_position()

        self.central_widget = QWidget()
        self.central_widget.setStyleSheet("""
            QWidget {
                background-color: rgba(25, 25, 25, 240);
                border-radius: 20px;
                border: 2px solid #0078d4;
                color: white;
            }
        """)
        self.setCentralWidget(self.central_widget)
        
        self.layout = QVBoxLayout(self.central_widget)
        
        # Header
        self.header = QLabel("ÁQUILA IA")
        self.header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header.setStyleSheet("border: none; color: #0078d4; margin-top: 10px;")
        self.layout.addWidget(self.header)
        
        # Chat
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("border: none; background: transparent; font-size: 13px; padding: 10px;")
        self.layout.addWidget(self.chat_display)
        
        # Input
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Pergunte algo sobre o que vê na tela...")
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: #333;
                border: 1px solid #555;
                padding: 10px;
                border-radius: 10px;
                margin-bottom: 5px;
            }
        """)
        self.input_field.returnPressed.connect(self.send_message)
        self.layout.addWidget(self.input_field)

        self.chat_display.append("<b>Áquila:</b> Olá! Sou sua assistente. Como posso ajudar você hoje?")

    def update_position(self):
        screen = QApplication.primaryScreen().availableGeometry()
        x = screen.width() - self.width - 30
        y = screen.height() - self.height - 30
        self.setGeometry(x, y, self.width, self.height)

    def send_message(self):
        text = self.input_field.text().strip()
        if text:
            self.chat_display.append(f"<br><b>Você:</b> {text}")
            self.input_field.clear()
            self.input_field.setEnabled(False)
            
            self.chat_display.append(f"<i>Áquila analisando tela e pensando...</i>")
            
            # Inicia o worker em thread separada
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
