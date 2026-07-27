import os
import sys
from PyQt6.QtWidgets import QWidget, QApplication, QLabel
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QPixmap, QFont

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

SUBTITLE_HEIGHT = 50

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

        self.resize(size, size + SUBTITLE_HEIGHT)

        self.subtitle_label = QLabel(self)
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 16px;
                font-weight: bold;
                background: rgba(0, 0, 0, 120);
                border-radius: 8px;
                padding: 4px 10px;
            }
        """)
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.hide()

        self._position_bottom_left()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._next_frame)
        self.set_idle()

        self._subtitle_timer = QTimer(self)
        self._subtitle_timer.setInterval(50)
        self._subtitle_timer.timeout.connect(self._update_subtitle)
        self._word_timings = []
        self._subtitle_start = 0
        self._last_word_idx = -1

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

    def show_subtitles(self, word_timings):
        self._word_timings = word_timings
        self._last_word_idx = -1
        if not word_timings:
            self.subtitle_label.hide()
            return
        self._subtitle_start = 0
        self._subtitle_timer.start()

    def hide_subtitle(self):
        self._subtitle_timer.stop()
        self.subtitle_label.hide()
        self._word_timings = []

    def hide_character(self):
        self.hide()
        self.timer.stop()
        self.hide_subtitle()

    def _update_subtitle(self):
        if not self._word_timings:
            return

        if self._subtitle_start == 0:
            self._subtitle_start = 1
            return

        self._subtitle_start += 50
        elapsed = self._subtitle_start

        idx = 0
        for i, (_, start_ms, end_ms) in enumerate(self._word_timings):
            if start_ms <= elapsed < end_ms:
                idx = i
                break
            if elapsed >= end_ms:
                idx = i + 1

        if idx != self._last_word_idx:
            self._last_word_idx = idx
            if idx < len(self._word_timings):
                word = self._word_timings[idx][0]
                self.subtitle_label.setText(word)
                self.subtitle_label.adjustSize()
                lw = self.subtitle_label.width()
                lh = self.subtitle_label.height()
                cx = (self.width() - lw) // 2
                cy = self._size + (SUBTITLE_HEIGHT - lh) // 2
                self.subtitle_label.move(max(0, cx), max(0, cy))
                self.subtitle_label.show()

        if elapsed >= self._word_timings[-1][2]:
            self.hide_subtitle()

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
        y = 0
        painter.drawPixmap(x, y, scaled)

    def _position_bottom_left(self):
        screen = QApplication.primaryScreen().availableGeometry()
        x = 20
        y = screen.height() - self.height() - 80
        self.move(x, y)
