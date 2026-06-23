import os
import sys
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QPixmap

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

class CharacterWidget(QWidget):
    def __init__(self, size=180):
        super().__init__()
        self._size = size

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.idle_frames = self._load_folder("IDLE-Aquila")
        self.speak_frames = self._load_folder("SPEAK-Aquila")
        self.current_frames = self.idle_frames
        self.current_idx = 0

        self.resize(size, size)
        self._position_bottom_left()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._next_frame)
        self.set_idle()

    def _asset_path(self, *parts):
        return os.path.join(ASSETS_DIR, "animations", *parts)

    def _load_folder(self, folder):
        path = self._asset_path(folder)
        frames = []
        if not os.path.isdir(path):
            return frames
        for f in sorted(os.listdir(path)):
            if f.endswith(".png"):
                pix = QPixmap(os.path.join(path, f))
                if not pix.isNull():
                    frames.append(pix)
        return frames

    def set_idle(self):
        self.current_frames = self.idle_frames
        self.current_idx = 0
        self.timer.setInterval(450)
        self.timer.start()
        self.show()

    def set_speaking(self):
        if not self.speak_frames:
            return
        self.current_frames = self.speak_frames
        self.current_idx = 0
        self.timer.setInterval(250)
        self.timer.start()

    def hide_character(self):
        self.hide()
        self.timer.stop()

    def _next_frame(self):
        if not self.current_frames:
            return
        self.current_idx = (self.current_idx + 1) % len(self.current_frames)
        self.update()

    def paintEvent(self, event):
        if not self.current_frames:
            return
        pix = self.current_frames[self.current_idx]
        scaled = pix.scaled(
            self._size, self._size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        painter = QPainter(self)
        x = (self.width() - scaled.width()) // 2
        y = (self.height() - scaled.height()) // 2
        painter.drawPixmap(x, y, scaled)

    def _position_bottom_left(self):
        screen = QApplication.primaryScreen().availableGeometry()
        x = 20
        y = screen.height() - self.height() - 80
        self.move(x, y)
