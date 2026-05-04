import mss
import pytesseract
from PIL import Image
import numpy as np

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

# if __name__ == "__main__":
#     vision = AquilaVision()
#     print(vision.get_text_from_screen())
