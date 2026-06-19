import mss
from PIL import Image
import numpy as np
import io
import base64
import easyocr

class AquilaVision:
    def __init__(self):
        self.sct = mss.mss()
        self._reader = None

    def _get_reader(self):
        if self._reader is None:
            self._reader = easyocr.Reader(['pt', 'en'], gpu=False)
        return self._reader

    def capture_screen(self):
        monitor = self.sct.monitors[1]
        screenshot = self.sct.grab(monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        return img

    def get_text_from_screen(self):
        try:
            img = self.capture_screen()
            np_img = np.array(img)
            reader = self._get_reader()
            results = reader.readtext(np_img)
            lines = [r[1] for r in results]
            return "\n".join(lines).strip()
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
