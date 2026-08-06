import os
import re
import html as htmlmod
from PyQt6.QtWidgets import QWidget, QApplication, QLabel
from PyQt6.QtCore import Qt, QTimer, QElapsedTimer
from PyQt6.QtGui import QPainter, QPixmap, QFont

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

SUB_WIDTH = 380
HOLD_BETWEEN_MS = 400

class Segment:
    __slots__ = ("text", "timings", "ranges", "start_ms", "end_ms", "offset")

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
        self._transient_timer = QTimer(self)
        self._transient_timer.setSingleShot(True)
        self._transient_timer.timeout.connect(self._hide_transient)
        self._listening = False
        self._segments = []
        self._current_seg = 0
        self._word_ranges = []
        self._word_timings = []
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

    def set_listening(self):
        """Estado de escuta (push-to-talk): mostra indicador de gravacao."""
        if not self.idle_frames:
            return
        self._subtitle_timer.stop()
        self._transient_timer.stop()
        self._listening = True
        self.current_frames = self.idle_frames
        self.current_idx = 0
        self.timer.setInterval(300)
        self.timer.start()
        self.resize(SUB_WIDTH, self._full_height)
        self._position_bottom_left()
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 13px;
                background: rgba(190, 20, 55, 225);
                border-radius: 10px;
                padding: 8px 14px;
                white-space: pre-wrap;
            }
        """)
        self.subtitle_label.setText(
            "<b style='color:#ffb3c1;'>●</b> Ouvindo... fale agora"
        )
        self.subtitle_label.show()
        self._reposition_label()

    def hide_listening(self):
        self._subtitle_timer.stop()
        self._transient_timer.stop()
        self._listening = False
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
        self.subtitle_label.hide()
        self.resize(self._size, self._base_height)
        self._position_bottom_left()
        self.set_idle()

    def show_transient_message(self, text, duration_ms=3500):
        """Mostra uma mensagem curta no espaco da legenda (ex.: avisos)."""
        self._subtitle_timer.stop()
        self.resize(SUB_WIDTH, self._full_height)
        self._position_bottom_left()
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.97);
                font-size: 14px;
                background: rgba(0, 0, 0, 220);
                border-radius: 10px;
                padding: 8px 14px;
                white-space: pre-wrap;
            }
        """)
        self.subtitle_label.setText(htmlmod.escape(text))
        self.subtitle_label.show()
        self._reposition_label()
        self._transient_timer.start(duration_ms)

    def _hide_transient(self):
        self.subtitle_label.hide()
        self.resize(self._size, self._base_height)
        self._position_bottom_left()

    def _compute_word_ranges(self, text, timings):
        text_words = re.findall(r'\S+', text)
        ranges = []
        ti = 0
        search_start = 0
        for tw, _, _ in timings:
            clean_tw = re.sub(r'\W', '', tw).lower()
            while ti < len(text_words):
                clean_tw2 = re.sub(r'\W', '', text_words[ti]).lower()
                if clean_tw == clean_tw2:
                    idx = text.find(text_words[ti], search_start)
                    if idx == -1:
                        idx = 0
                    start = idx
                    end = idx + len(text_words[ti])
                    ranges.append((start, end))
                    search_start = end
                    ti += 1
                    break
                ti += 1
            else:
                ranges.append((0, 0))
        return ranges

    def _build_segments(self, text, timings, ranges):
        breaks = [0]
        for m in re.finditer(r'[.!?;:]+[\s]*', text):
            breaks.append(m.end())
        if breaks[-1] < len(text):
            breaks.append(len(text))

        segs = []
        seg_idx = 0
        for bi in range(len(breaks) - 1):
            s = Segment()
            s.start_ms = None
            s.end_ms = None
            seg_words = []
            seg_ranges = []
            while seg_idx < len(timings):
                r = ranges[seg_idx]
                if r == (0, 0) or r[0] >= breaks[bi + 1]:
                    break
                word_start = timings[seg_idx][1]
                word_end = timings[seg_idx][2]
                if s.start_ms is None or word_start < s.start_ms:
                    s.start_ms = word_start
                if s.end_ms is None or word_end > s.end_ms:
                    s.end_ms = word_end
                seg_words.append(timings[seg_idx])
                seg_ranges.append(r)
                seg_idx += 1

            if seg_words:
                s.timings = seg_words
                s.ranges = seg_ranges
                s.offset = breaks[bi]
                s.text = text[breaks[bi]:breaks[bi + 1]]
                segs.append(s)

        return segs

    def show_subtitles(self, word_timings, original_text=""):
        self._word_timings = word_timings
        if not word_timings or not original_text:
            return
        self._transient_timer.stop()
        self._word_ranges = self._compute_word_ranges(original_text, word_timings)
        self._segments = self._build_segments(original_text, word_timings, self._word_ranges)
        self._current_seg = 0
        self._last_word_idx = -1
        self._subtitle_elapsed.start()
        self.resize(SUB_WIDTH, self._full_height)
        self._position_bottom_left()
        self.subtitle_label.show()
        self._subtitle_timer.start()

    def hide_subtitle(self):
        self._subtitle_timer.stop()
        self._transient_timer.stop()
        self._listening = False
        self.subtitle_label.hide()
        self._segments = []
        self._word_timings = []
        self._word_ranges = []
        self.resize(self._size, self._base_height)
        self._position_bottom_left()

    def hide_character(self):
        self.hide()
        self.timer.stop()
        self.hide_subtitle()

    def _update_subtitle(self):
        if not self._segments:
            return
        elapsed = self._subtitle_elapsed.elapsed()

        seg = self._segments[self._current_seg]
        total_seg_time = seg.end_ms - seg.start_ms + HOLD_BETWEEN_MS
        seg_elapsed = elapsed - seg.start_ms

        if seg_elapsed > total_seg_time:
            if self._current_seg + 1 < len(self._segments):
                self._current_seg += 1
                self._last_word_idx = -1
                self.subtitle_label.clear()
                return
            else:
                if elapsed >= self._segments[-1].end_ms + 2000:
                    self.hide_subtitle()
                return

        if seg_elapsed < 0:
            if self._last_word_idx == -2:
                return
            self._last_word_idx = -2
            html = f'<span style="color: rgba(255,255,255,0.45);">{htmlmod.escape(seg.text)}</span>'
            self.subtitle_label.setText(html)
            self._reposition_label()
            return

        idx = len(seg.timings) - 1
        for i, (_, ws, _) in enumerate(seg.timings):
            if elapsed < ws:
                idx = max(0, i - 1) if i > 0 else 0
                break

        if idx != self._last_word_idx and idx < len(seg.timings):
            self._last_word_idx = idx
            r = seg.ranges[idx]
            rel_start = r[0] - seg.offset
            rel_end = r[1] - seg.offset
            before = htmlmod.escape(seg.text[:rel_start])
            current = htmlmod.escape(seg.text[rel_start:rel_end])
            after = htmlmod.escape(seg.text[rel_end:])
            html = (
                f'<span style="color: rgba(255,255,255,0.45);">{before}</span>'
                f'<span style="color: #00d4ff; font-weight: bold;">{current}</span>'
                f'<span style="color: rgba(255,255,255,0.8);">{after}</span>'
            )
            self.subtitle_label.setText(html)
            self._reposition_label()

    def _reposition_label(self):
        self.subtitle_label.adjustSize()
        lw = self.subtitle_label.width()
        cx = (SUB_WIDTH - lw) // 2
        lh = self.subtitle_label.height()
        cy = self._size + (self._full_height - self._size - lh) // 2
        self.subtitle_label.move(max(0, cx), max(0, cy))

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
