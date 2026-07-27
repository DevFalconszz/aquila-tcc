import os
import re
import html as htmlmod
from PyQt6.QtWidgets import QWidget, QApplication, QLabel
from PyQt6.QtCore import Qt, QTimer, QElapsedTimer
from PyQt6.QtGui import QPainter, QPixmap, QFont

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

SUB_WIDTH = 380

class CharacterWidget(QWidget):
    def __init__(self, size=180):
        super().__init__()
        self._size = size
        self._base_height = size
        self._full_height = size + 100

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

        self.resize(size, self._base_height)
        self._position_bottom_left()

        self.subtitle_label = QLabel(self)
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setTextFormat(Qt.TextFormat.RichText)
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.85);
                font-size: 14px;
                background: rgba(0, 0, 0, 90);
                border-radius: 10px;
                padding: 8px 14px;
                white-space: pre-wrap;
            }
        """)
        self.subtitle_label.setFixedWidth(SUB_WIDTH)
        self.subtitle_label.hide()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._next_frame)
        self.set_idle()

        self._subtitle_timer = QTimer(self)
        self._subtitle_timer.setInterval(50)
        self._subtitle_timer.timeout.connect(self._update_subtitle)
        self._word_timings = []
        self._original_text = ""
        self._word_ranges = []
        self._subtitle_elapsed = QElapsedTimer()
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

    def _compute_word_ranges(self, text, timings):
        text_words = re.findall(r'\S+', text)
        ranges = []
        ti = 0
        for tw, _, _ in timings:
            clean_tw = re.sub(r'\W', '', tw).lower()
            while ti < len(text_words):
                clean_tw2 = re.sub(r'\W', '', text_words[ti]).lower()
                if clean_tw == clean_tw2:
                    start = text.index(text_words[ti], ranges[-1][1] if ranges else 0)
                    end = start + len(text_words[ti])
                    ranges.append((start, end))
                    ti += 1
                    break
                ti += 1
            else:
                ranges.append((0, 0))
        return ranges

    def show_subtitles(self, word_timings, original_text=""):
        self._word_timings = word_timings
        self._original_text = original_text
        self._last_word_idx = -1
        if not word_timings:
            return
        self._word_ranges = self._compute_word_ranges(original_text, word_timings)
        self._subtitle_active = True
        self._subtitle_elapsed.start()
        self.resize(self._size, self._full_height)
        self._position_bottom_left()
        self.subtitle_label.show()
        self._subtitle_timer.start()

    def hide_subtitle(self):
        self._subtitle_timer.stop()
        self.subtitle_label.hide()
        self._word_timings = []
        self._original_text = ""
        self._word_ranges = []
        self._subtitle_active = False
        self.resize(self._size, self._base_height)
        self._position_bottom_left()

    def hide_character(self):
        self.hide()
        self.timer.stop()
        self.hide_subtitle()

    def _update_subtitle(self):
        if not self._word_timings:
            return
        elapsed = self._subtitle_elapsed.elapsed()

        idx = 0
        for i, (_, start_ms, end_ms) in enumerate(self._word_timings):
            if start_ms <= elapsed < end_ms:
                idx = i
                break
            if elapsed >= end_ms:
                idx = i + 1

        if idx != self._last_word_idx:
            self._last_word_idx = idx
            if idx < len(self._word_ranges) and self._word_ranges[idx] != (0, 0):
                r = self._word_ranges[idx]
                text = self._original_text
                before = htmlmod.escape(text[:r[0]])
                current = htmlmod.escape(text[r[0]:r[1]])
                after = htmlmod.escape(text[r[1]:])
                html = (
                    f'<span style="color: rgba(255,255,255,0.45);">{before}</span>'
                    f'<span style="color: #00d4ff; font-weight: bold;">{current}</span>'
                    f'<span style="color: rgba(255,255,255,0.8);">{after}</span>'
                )
                self.subtitle_label.setText(html)

                lh = self.subtitle_label.height()
                lw = self.subtitle_label.width()
                cx = (SUB_WIDTH - lw) // 2
                cy = self._size + (self._full_height - self._size - lh) // 2
                self.subtitle_label.move(max(0, cx), max(0, cy))

        if elapsed >= self._word_timings[-1][2] + 1500:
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
