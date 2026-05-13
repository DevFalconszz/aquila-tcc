import mss
import pytesseract
from PIL import Image
import numpy as np
import io
import base64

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
            # 1. Converte para escala de cinza
            gray = img.convert('L')
            
            # 2. Aumenta o contraste/brilho para destacar texto (ajuda em barras de busca)
            # Vamos usar o numpy para um thresholding simples que ajuda o Tesseract
            np_img = np.array(gray)
            
            # OCR em múltiplas escalas ou modos pode ajudar, mas o básico com pré-processamento é melhor
            text = pytesseract.image_to_string(gray, lang='por+eng', config='--psm 3')
            
            # Tenta um segundo modo (psm 11 - sparse text) se o primeiro falhar em achar URLs
            if "http" not in text.lower():
                 text += "\n" + pytesseract.image_to_string(gray, config='--psm 11')
                 
            return text.strip()
        except Exception as e:
            return f"Erro no OCR: {str(e)}"

    def get_image_base64(self):
        try:
            img = self.capture_screen()
            # Redimensionar para acelerar o processamento do moondream
            img.thumbnail((1024, 1024))
            
            buffered = io.BytesIO()
            img.save(buffered, format="JPEG", quality=85)
            return base64.b64encode(buffered.getvalue()).decode('utf-8')
        except Exception as e:
            print(f"Erro ao converter imagem: {e}")
            return None

# if __name__ == "__main__":
#     vision = AquilaVision()
#     print(vision.get_text_from_screen())
