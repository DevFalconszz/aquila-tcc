import os
import re
import json
import html as htmlmod
from PyQt6.QtWidgets import QWidget, QApplication, QLabel
from PyQt6.QtCore import Qt, QTimer, QElapsedTimer
from PyQt6.QtGui import QPainter, QPixmap

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

SUB_WIDTH = 380
HOLD_BETWEEN_MS = 400

SETTINGS_DIR = os.path.expanduser("~/.config/aquila")
SETTINGS_PATH = os.path.join(SETTINGS_DIR, "settings.json")


class Segment:
    __slots__ = ("text", "timings", "ranges", "start_ms", "end_ms", "offset")


class CharacterWidget(QWidget):
    """Personagem da Aquila.

    A janela tem TAMANHO FIXO (SUB_WIDTH x full_height) em qualquer estado:
    a personagem pode ser arrastada para qualquer lugar da tela e a legenda
    aparece em um espaco reservado ACIMA dela ou ABAIXO dela, dependendo da
    posicao vertical da personagem na tela.
    """

    # Nomes dos 4 quadrantes (ordem: inferior-esquerdo, inferior-direito,
    # superior-esquerdo, superior-direito), usados no menu da bandeja e nos
    # avisos de movimento.
    QUADRANT_NAMES = [
        "canto inferior esquerdo",
        "canto inferior direito",
        "canto superior esquerdo",
        "canto superior direito",
    ]

    def __init__(self, size=180):
        super().__init__()
        self._size = size
        self._full_height = size + 100
        self.quadrant = self._load_quadrant()
        self._char_at_top = self.quadrant >= 2

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Estado de arrasto (drag livre)
        self._dragging = False
        self._drag_start = None

        self.idle_frames = self._load_folder("IDLE-Aquila")
        self.speak_frames = self._load_folder("SPEAK-Aquila")
        self.current_frames = self.idle_frames
        self.current_idx = 0

        # Tamanho FIXO: nunca muda, entao a personagem nunca sobe/desce.
        self.resize(SUB_WIDTH, self._full_height)
        self.setMouseTracking(True)
        # Restaura posicao salva ou usa quadrant como padrao
        if not self._load_position():
            self._position_quadrant()

        self.subtitle_label = QLabel(self)
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setTextFormat(Qt.TextFormat.RichText)
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.95);
                font-size: 14px;
                background: rgba(0, 0, 0, 235);
                border-radius: 10px;
                padding: 8px 14px;
                white-space: pre-wrap;
            }
        """)
        # Largura e altura dinamicas: ajustadas pelo _reposition_label
        self.subtitle_label.hide()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._next_frame)
        self.set_idle()

        self._subtitle_timer = QTimer(self)
        self._subtitle_timer.setInterval(50)
        self._subtitle_timer.timeout.connect(self._update_subtitle)

        self._transient_timer = QTimer(self)
        self._transient_timer.setSingleShot(True)
        self._transient_timer.timeout.connect(self.hide_subtitle)
        self._listening = False
        self._segments = []
        self._current_seg = 0
        self._word_ranges = []
        self._word_timings = []
        self._subtitle_elapsed = QElapsedTimer()
        self._last_word_idx = -1

    # ---- Quadrantes ----------------------------------------------------

    def _load_quadrant(self):
        try:
            with open(SETTINGS_PATH) as f:
                q = int(json.load(f).get("character_quadrant", 0))
            return q % 4
        except Exception:
            return 0

    def _save_quadrant(self):
        try:
            os.makedirs(SETTINGS_DIR, exist_ok=True)
            data = {}
            try:
                with open(SETTINGS_PATH) as f:
                    data = json.load(f)
            except Exception:
                pass
            data["character_quadrant"] = self.quadrant
            with open(SETTINGS_PATH, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def _load_position(self):
        """Restaura posicao salva (x, y). Retorna True se encontrou."""
        try:
            with open(SETTINGS_PATH) as f:
                data = json.load(f)
            x = data.get("character_x")
            y = data.get("character_y")
            if x is not None and y is not None:
                x, y = self._clamp_to_screen((int(x), int(y)))
                self.move(x, y)
                self._update_char_at_top()
                return True
        except Exception:
            pass
        return False

    def _save_position(self):
        """Salva posicao atual (x, y) no settings.json."""
        try:
            os.makedirs(SETTINGS_DIR, exist_ok=True)
            data = {}
            try:
                with open(SETTINGS_PATH) as f:
                    data = json.load(f)
            except Exception:
                pass
            data["character_x"] = self.x()
            data["character_y"] = self.y()
            with open(SETTINGS_PATH, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def _update_char_at_top(self):
        """Atualiza _char_at_top baseado na posicao y real na tela."""
        screen = QApplication.primaryScreen().availableGeometry()
        center_y = self.y() + self.height() // 2
        self._char_at_top = center_y < screen.height() // 2

    # ---- Arrasto (drag livre) -------------------------------------------

    def _clamp_to_screen(self, pos):
        """Garante que personagem e legenda fiquem visiveis na tela.
        
        Calcula os limites baseado na posicao real da personagem e da legenda:
        - Personagem sempre visivel
        - Legenda sempre visivel (acima ou abaixo da personagem)
        - Bordas laterais mais apertadas (personagem nao sai da tela)
        """
        screen = QApplication.primaryScreen().availableGeometry()
        sx, sy = screen.x(), screen.y()
        sw, sh = screen.width(), screen.height()
        x, y = pos.x(), pos.y()
        
        # Largura da legenda estimada (max 400px, centralizada no widget)
        sub_w = min(400, self.width())
        
        # Altura da legenda estimada (ate ~80px)
        sub_h = 80
        
        # Posicao do sprite da personagem dentro do widget
        # char_y_no_widget: 0 se char_at_top, 100 se char embaixo
        char_y_in_widget = 0 if self._char_at_top else (self._full_height - self._size)
        
        # Posicao da legenda dentro do widget
        if self._char_at_top:
            # Legenda abaixo da personagem
            sub_y_in_widget = self._size + 12
        else:
            # Legenda acima da personagem
            sub_y_in_widget = 12
        
        # --- Limites verticais ---
        # Borda superior: legenda (se acima) ou personagem nao pode sair
        top_limit = sy - sub_y_in_widget
        # Borda inferior: personagem ou legenda (se abaixo) nao pode sair
        bottom_limit = sy + sh - (char_y_in_widget + self._size)
        if self._char_at_top:
            # Legenda embaixo: precisa caber ate sub_y + sub_h
            bottom_limit = sy + sh - (sub_y_in_widget + sub_h)
        
        y = max(top_limit, min(y, bottom_limit))
        
        # --- Limites horizontais ---
        # Margem pequena para a legenda nao sair lateralmente
        left_margin = max(0, (self.width() - sub_w) // 2)
        right_margin = max(0, (self.width() - sub_w) // 2)
        x = max(sx - left_margin, min(x, sx + sw - self.width() + right_margin))
        
        return int(x), int(y)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._drag_start = event.globalPosition().toPoint() - self.pos()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._dragging and self._drag_start is not None:
            new_pos = event.globalPosition().toPoint() - self._drag_start
            x, y = self._clamp_to_screen(new_pos)
            self.move(x, y)
            self._update_char_at_top()
            self._reposition_label()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._dragging:
            self._dragging = False
            self._drag_start = None
            # Snap de volta para dentro da tela se necessario
            x, y = self._clamp_to_screen(self.pos())
            self.move(x, y)
            self._save_position()
            event.accept()

    def set_quadrant(self, n):
        """Move a personagem para um dos 4 quadrantes (0 a 3)."""
        self.quadrant = n % 4
        self._char_at_top = self.quadrant >= 2
        self._position_quadrant()
        # Clamp para garantir que ficou dentro da tela
        x, y = self._clamp_to_screen(self.pos())
        self.move(x, y)
        self._reposition_label()
        self._save_position()

    def next_quadrant(self):
        """Cicla para o proximo quadrante. Retorna o novo indice."""
        self.set_quadrant((self.quadrant + 1) % 4)
        return self.quadrant

    def _position_quadrant(self):
        screen = QApplication.primaryScreen().availableGeometry()
        w = self.width()
        h = self.height()
        if self.quadrant == 0:      # inferior esquerdo
            x = 20
            y = screen.height() - h - 20
        elif self.quadrant == 1:    # inferior direito
            x = screen.width() - w - 20
            y = screen.height() - h - 20
        elif self.quadrant == 2:    # superior esquerdo
            x = 20
            y = 20
        else:                       # superior direito
            x = screen.width() - w - 20
            y = 20
        self.move(x, y)

    # ---- Frames / animacao ---------------------------------------------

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
        self.subtitle_label.show()
        self._set_listening_html("Ouvindo... fale agora")
        self._reposition_label()

    def set_listening_text(self, text):
        """Atualiza a transcricao parcial enquanto o usuario fala."""
        if not self._listening:  # ignora transcricoes atrasadas apos soltar a tecla
            return
        if not text.strip():
            return
        self._set_listening_html("Ouvindo: " + text)
        self._reposition_label()

    def _set_listening_html(self, content):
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
            "<b style='color:#ffb3c1;'>●</b> " + htmlmod.escape(content)
        )

    def show_transient_message(self, text, duration_ms=3500):
        """Mostra uma mensagem curta no espaco da legenda (ex.: avisos)."""
        self._subtitle_timer.stop()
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

    def hide_listening(self):
        self._subtitle_timer.stop()
        self._transient_timer.stop()
        self._listening = False
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.95);
                font-size: 14px;
                background: rgba(0, 0, 0, 235);
                border-radius: 10px;
                padding: 8px 14px;
                white-space: pre-wrap;
            }
        """)
        self.subtitle_label.hide()
        self.set_idle()

    # ---- Legendas (karaoke) --------------------------------------------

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

    def is_subtitling(self):
        """True se a personagem esta exibindo legendas de fala (karaoke)."""
        return bool(self._segments)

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
        """Posiciona a legenda de forma inteligente:
        - Largura se adapta ao conteudo (200-400px)
        - Posicao acima ou abaixo baseada na posicao da personagem na tela
        - Janela com tamanho fixo, legenda sempre visivel dentro dela"""
        # Largura adaptativa: ajusta ao conteudo
        self.subtitle_label.adjustSize()
        lw = min(max(self.subtitle_label.width(), 200), 400)
        self.subtitle_label.setFixedWidth(lw)

        # Calcula posicao baseado na posicao real da personagem na tela
        screen = QApplication.primaryScreen().availableGeometry()
        char_center_y = self.y() + self.height() // 2
        char_at_top_half = char_center_y < screen.height() // 2

        # Altura da legenda apos ajuste
        self.subtitle_label.adjustSize()
        lh = self.subtitle_label.height()

        # Personagem na metade superior -> legenda embaixo
        # Personagem na metade inferior -> legenda em cima
        if char_at_top_half:
            cy = self._size + 12
        else:
            cy = 12

        # Centraliza horizontalmente na janela
        cx = (self.width() - lw) // 2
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
        if self._char_at_top:
            y = 0
        else:
            # Personagem apoiada na borda inferior da janela
            y = self.height() - scaled.height()
        painter.drawPixmap(x, y, scaled)
