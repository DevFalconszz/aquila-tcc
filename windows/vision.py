import mss
import pytesseract
import os
from PIL import Image
import numpy as np
import io
import base64

# Configuração do Tesseract para Windows
if os.name == 'nt':
    tesseract_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Tesseract-OCR', 'tesseract.exe')
    ]
    for path in tesseract_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            break

class AquilaVision:
    def __init__(self):
        self.sct = mss.mss()

    def capture_screen(self):
        # Captura o monitor principal
        monitor = self.sct.monitors[1]
        screenshot = self.sct.grab(monitor)
        # Converte para Image do PIL
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        return img

    def get_text_from_screen(self):
        try:
            img = self.capture_screen()
            # Converte para escala de cinza para melhorar o OCR
            text = pytesseract.image_to_string(img, lang='por+eng')
            return text.strip()
        except Exception as e:
            return f"Erro no OCR: {str(e)}"

    def get_image_base64(self):
        try:
            img = self.capture_screen()
            img.thumbnail((1024, 1024))
            buffered = io.BytesIO()
            img.save(buffered, format="JPEG", quality=85)
            return base64.b64encode(buffered.getvalue()).decode('utf-8')
        except Exception as e:
            print(f"Erro ao converter imagem: {e}")
            return None

    def save_screenshot(self, path="/tmp/aquila_screen.jpg"):
        try:
            img = self.capture_screen()
            img.thumbnail((1920, 1080))
            img.save(path, format="JPEG", quality=85)
            return path
        except Exception as e:
            print(f"Erro ao salvar screenshot: {e}")
            return None

# if __name__ == "__main__":
#     vision = AquilaVision()
#     print(vision.get_text_from_screen())
