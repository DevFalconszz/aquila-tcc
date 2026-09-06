import os
import re
import json
import html as htmlmod
from PyQt6.QtWidgets import QWidget, QApplication, QLabel
from PyQt6.QtCore import Qt, QTimer, QElapsedTimer
from PyQt6.QtGui import QPainter, QPixmap, QFont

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

    # Constantes de legenda
    SUB_MAX_WIDTH = 380
    SUB_MIN_WIDTH = 220
    SUB_MAX_LINES = 2
    SUB_LINE_HEIGHT = 20  # px/linha aprox. (font 14 + line spacing)
    SUB_PADDING = 20  # padding vertical + borda do QLabel
    SUB_MARGIN = 16  # espaco entre personagem e legenda
    # Linhas reservadas na janela: usamos 3 para dar margem ao karaoke
    # (rich text) que nao trunca, sem nunca invadir a personagem.
    SUB_RESERVED_LINES = 3

    def __init__(self, size=180):
        super().__init__()
        self._size = size
        # Espaco reservado para a legenda = RESUMO (ReservedLines) + padding + margem.
        self._sub_area = (self.SUB_RESERVED_LINES * self.SUB_LINE_HEIGHT) + self.SUB_PADDING + self.SUB_MARGIN
        self._full_height = size + self._sub_area
        self._char_at_top = False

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
        # Restaura posicao salva ou usa posicao padrao
        if not self._load_position():
            self._position_bottom_left()

        self.subtitle_label = QLabel(self)
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setTextFormat(Qt.TextFormat.RichText)
        self.subtitle_label.setWordWrap(True)
        # Importante: transparente a eventos de mouse para que cliques
        # na area da legenda passem para a personagem (permite arrastar)
        self.subtitle_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.95);
                font-size: 14px;
                background: rgba(0, 0, 0, 230);
                border: 1px solid rgba(0, 0, 0, 200);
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
        self._transient_timer.timeout.connect(self._hide_transient)
        self._listening = False
        self._segments = []
        self._current_seg = 0
        self._word_ranges = []
        self._word_timings = []
        self._subtitle_elapsed = QElapsedTimer()
        self._last_word_idx = -1

    # ---- Asset loading ---------------------------------------------------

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

    # ---- Animacao --------------------------------------------------------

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

    # ---- Posicao / settings ----------------------------------------------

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

    def _position_bottom_left(self):
        screen = QApplication.primaryScreen().availableGeometry()
        x = 20
        y = screen.height() - self.height() - 80
        self.move(x, y)
        self._update_char_at_top()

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

        # Largura e altura da legenda estimada (SUB_RESERVED_LINES linhas)
        sub_h = self.SUB_RESERVED_LINES * self.SUB_LINE_HEIGHT

        # Posicao do sprite da personagem dentro do widget
        char_y_in_widget = 0 if self._char_at_top else (self._full_height - self._size)

        # Posicao da legenda dentro do widget (mesma logica de _reposition_label)
        if self._char_at_top:
            # Legenda abaixo da personagem
            sub_y_in_widget = self._size + self.SUB_MARGIN
        else:
            # Legenda acima da personagem (ancorada no topo da area reservada)
            sub_y_in_widget = self._full_height - self._size - self.SUB_MARGIN - sub_h

        # --- Limites verticais ---
        # Borda superior: personagem ou legenda (se acima) nao pode sair
        if self._char_at_top:
            # Sprite no topo do widget: precisa ficar dentro da borda superior
            top_limit = sy
        else:
            # Legenda acima da personagem: precisa caber ate o topo da tela
            top_limit = sy - sub_y_in_widget
        # Borda inferior: personagem ou legenda (se abaixo) nao pode sair
        if self._char_at_top:
            # Legenda embaixo: precisa caber ate sub_y + sub_h
            bottom_limit = sy + sh - (sub_y_in_widget + sub_h)
        else:
            bottom_limit = sy + sh - (char_y_in_widget + self._size)

        y = max(top_limit, min(y, bottom_limit))

        # --- Limites horizontais ---
        # Barreiras laterais finas: deixa a personagem chegar perto das
        # bordas da tela. A janela (SUB_WIDTH, transparente) pode ultrapassar
        # a borda ate (largura - sprite)//2, mantendo o SPRITE totalmente
        # visivel na tela (o sprite fica centralizado na janela).
        side_overhang = max(0, (self.width() - self._size) // 2)
        x = max(sx - side_overhang, min(x, sx + sw - self.width() + side_overhang))

        return int(x), int(y)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._drag_start = event.globalPosition().toPoint() - self.pos()
            # Se a personagem estiver falando (karaoke ativo), mantem a
            # legenda visivel durante o arrasto. Se ja terminou de falar,
            # esconde a ultima legenda ao comecar a mover.
            if not self.is_subtitling():
                self.hide_subtitle()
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

    # ---- Listening state -------------------------------------------------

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

    def set_listening_text(self, text):
        """Atualiza a transcricao parcial enquanto o usuario fala."""
        if not self._listening:
            return
        if not text.strip():
            return
        self.subtitle_label.setText(
            "<b style='color:#ffb3c1;'>●</b> Ouvindo: " + htmlmod.escape(text)
        )
        self._reposition_label()

    def hide_listening(self):
        self._subtitle_timer.stop()
        self._transient_timer.stop()
        self._listening = False
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.95);
                font-size: 14px;
                background: rgba(0, 0, 0, 230);
                border: 1px solid rgba(0, 0, 0, 200);
                border-radius: 10px;
                padding: 8px 14px;
                white-space: pre-wrap;
            }
        """)
        self.subtitle_label.hide()
        self.set_idle()

    # ---- Transient messages ----------------------------------------------

    def show_transient_message(self, text, duration_ms=3500):
        """Mostra uma mensagem curta no espaco da legenda (ex.: avisos).
        
        Se houver legendas de fala ativas (karaoke), nao interrompe - 
        apenas agenda a mensagem para depois."""
        if self._segments:
            # Ha legendas de fala ativas: nao interrompe
            return
        self._transient_timer.stop()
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

    # ---- Legendas (karaoke) --------------------------------------------

    def is_subtitling(self):
        """True se a personagem esta exibindo legendas de fala (karaoke)."""
        return bool(self._segments)

    def _compute_word_ranges(self, text, timings):
        """Mapeia cada palavra do TTS para um intervalo [start, end) no texto.

        Alinhamento ORDENADO com tolerancia: para cada palavra falada, procura
        o proximo token do texto num buffer de ate 8 palavras. Se nao achar,
        marca (0, 0) e NAO avanca o cursor - assim uma palavra estranha do TTS
        (fora do texto, fora de ordem) nao consome o restante do texto, e as
        frases seguintes continuam sendo alinhadas normalmente.
        """
        text_words = re.findall(r'\S+', text)
        ranges = []
        ti = 0
        search_start = 0
        for tw, _, _ in timings:
            clean_tw = re.sub(r'\W', '', tw).lower()
            found = False
            for k in range(ti, min(ti + 8, len(text_words))):
                clean_tw2 = re.sub(r'\W', '', text_words[k]).lower()
                if clean_tw == clean_tw2:
                    idx = text.find(text_words[k], search_start)
                    if idx == -1:
                        idx = text.find(text_words[k], 0)
                    if idx == -1:
                        idx = 0
                    start = idx
                    end = idx + len(text_words[k])
                    ranges.append((start, end))
                    search_start = end
                    ti = k + 1
                    found = True
                    break
            if not found:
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
                if r[0] >= breaks[bi + 1]:
                    break
                if r == (0, 0):
                    # Palavra sem mapeamento no texto (o TTS falou algo fora
                    # do texto ou fora de ordem). NAO derruba o segmento nem
                    # a cadeia: apenas pula essa palavra e segue, garantindo
                    # que TODAS as frases seguintes continuem sendo geradas.
                    seg_idx += 1
                    continue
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
        # Normaliza quebras de linha (paragrafos) para espacos, evitando que
        # a legenda de um segmento pule linhas e saia da area, ficando oculta
        # apos o primeiro paragrafo.
        text = re.sub(r'\s+', ' ', original_text).strip()
        self._word_ranges = self._compute_word_ranges(text, word_timings)
        self._segments = self._build_segments(text, word_timings, self._word_ranges)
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
        # Limpa o texto para que _reposition_label (chamado durante o arrasto)
        # nao volte a exibir a ultima legenda travada. Sem isso, a "garantia de
        # visibilidade" de _reposition_label faria .show() de novo no arrasto.
        self.subtitle_label.clear()
        self._segments = []
        self._word_timings = []
        self._word_ranges = []

    def hide_character(self):
        self.hide()
        self.timer.stop()
        self.hide_subtitle()

    def _show_segment_initial(self, seg):
        """Mostra o texto completo do segmento atenuado (antes de qualquer
        palavra ser destacada). Garante que haja sempre conteudo na tela,
        mesmo durante pausas entre paragrafos."""
        html = (
            f'<span style="color: rgba(255,255,255,0.55);">'
            f'{htmlmod.escape(seg.text)}</span>'
        )
        self.subtitle_label.setText(html)
        self.subtitle_label.show()
        self._reposition_label()

    def _update_subtitle(self):
        if not self._segments:
            return
        elapsed = self._subtitle_elapsed.elapsed()

        seg = self._segments[self._current_seg]
        total_seg_time = seg.end_ms - seg.start_ms + HOLD_BETWEEN_MS
        seg_elapsed = elapsed - seg.start_ms

        if seg_elapsed > total_seg_time:
            if self._current_seg + 1 < len(self._segments):
                # Avanca para o proximo segmento e ja o mostra imediatamente,
                # sem deixar a legenda vazia entre paragrafos.
                self._current_seg += 1
                self._last_word_idx = -1
                next_seg = self._segments[self._current_seg]
                self._show_segment_initial(next_seg)
                return
            else:
                if elapsed >= self._segments[-1].end_ms + 2000:
                    self.hide_subtitle()
                else:
                    # Mantem o ultimo segmento visivel ate a fala terminar.
                    self._show_segment_initial(self._segments[-1])
                return

        if seg_elapsed < 0:
            if self._last_word_idx == -2:
                return
            self._last_word_idx = -2
            self._show_segment_initial(seg)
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
    def _wrap_text_lines(self, text, max_lines):
        """Quebra um texto plano em ate max_lines linhas que cabem na
        largura, usando QFontMetrics. Preenche cada linha com o maximo
        de palavras completas possivel."""
        from PyQt6.QtGui import QFontMetrics
        fm = QFontMetrics(self.subtitle_label.font())
        width = self.SUB_MAX_WIDTH - 28  # desconta padding horizontal
        # IMPORTANTE: usa apenas unescape, NUNCA remove '<...>' com regex.
        # O regex r'<[^>]+>' apagaria conteudo legitimo como '<admin>' ou
        # 'a < b' (ja escapado para &lt;...&gt;), fazendo a legenda sumir.
        plain = htmlmod.unescape(str(text))
        plain = " ".join(plain.split("\n")).split(" ")

        lines = []
        cur = ""
        for w in plain:
            if not w:
                continue
            trial = (cur + " " + w).strip() if cur else w
            need_new = fm.horizontalAdvance(trial) > width
            if cur and not need_new:
                cur = trial
            elif not cur:
                cur = w
            else:
                lines.append(cur)
                cur = w
                if len(lines) == max_lines:
                    break
        if cur and len(lines) < max_lines:
            lines.append(cur)

        # Garante que nao retornamos mais do que max_lines
        return lines[:max_lines]

    def _truncate_to_lines(self, text, max_lines):
        """Trunca texto para caber em max_lines linhas com '...'."""
        from PyQt6.QtGui import QFontMetrics
        fm = QFontMetrics(self.subtitle_label.font())
        width = self.SUB_MAX_WIDTH - 28
        # Apenas unescape (nao remove '<...>' via regex) para preservar
        # conteudo legitimo como '<admin>' e comparacoes 'a < b'.
        plain = htmlmod.unescape(str(text)).replace("\n", " ")
        words = [w for w in plain.split(" ") if w]

        lines = self._wrap_text_lines(" ".join(words), max_lines)
        shown = [w for l in lines for w in l.split(" ") if w]
        # Se ha texto sobrando, aplica ellipsis na ultima linha
        if len(shown) < len(words) and lines:
            while lines and fm.horizontalAdvance(lines[-1] + " \u2026") > width:
                lines[-1] = lines[-1].rstrip()[:-1]
            lines[-1] = lines[-1].rstrip() + " \u2026"
        return lines

    def _reposition_label(self):
        """Posiciona a legenda de forma inteligente.

        - Textos simples/transient: truncado para <= SUB_MAX_LINES linhas
          com '...' quando necessario.
        - Texto rico (karaoke): preserva as cores e usa wordWrap, com a
          altura limitada a SUB_MAX_LINES linhas para nunca invadir a
          personagem.
        A legenda fica ACIMA ou ABAIXO da personagem, nunca sobrepoe.
        """
        from PyQt6.QtGui import QFontMetrics
        lw = self.SUB_MAX_WIDTH
        self.subtitle_label.setFixedWidth(lw)

        fm = QFontMetrics(self.subtitle_label.font())

        current_text = self.subtitle_label.text()
        is_rich = "<" in current_text and ">" in current_text

        if not is_rich:
            plain = htmlmod.unescape(current_text)  # nao remove '<...>' (conteudo legitimo)
            if plain.strip():
                n_needed = max(1, fm.horizontalAdvance(plain) // max((lw - 28), 1) + 1)
                if n_needed > self.SUB_MAX_LINES:
                    lines = self._truncate_to_lines(plain, self.SUB_MAX_LINES)
                    self.subtitle_label.setText("<br>".join(htmlmod.escape(l) for l in lines))

        # Ajusta o layout do texto (wordWrap) — SEM setFixedHeight, que
        # antes travava a legenda em 1 linha. O truncamento de textos
        # longos (acima) ja garante no maximo SUB_MAX_LINES linhas.
        self.subtitle_label.adjustSize()

        # Posicao na janela (acima ou abaixo da personagem)
        sub_h = self.subtitle_label.height()
        screen = QApplication.primaryScreen().availableGeometry()
        char_center_y = self.y() + self.height() // 2
        char_at_top_half = char_center_y < screen.height() // 2
        self._char_at_top = char_at_top_half

        if char_at_top_half:
            cy = self._size + self.SUB_MARGIN
        else:
            cy = self._full_height - self._size - self.SUB_MARGIN - sub_h

        cx = (self.width() - lw) // 2
        self.subtitle_label.move(max(0, cx), max(0, cy))

        # Garantia de visibilidade: se ha conteudo para exibir, nunca deixa
        # a legenda invisivel (protege contra sumir por HTML malformado).
        if self.subtitle_label.text().strip():
            self.subtitle_label.show()

    # ---- Frame animation ------------------------------------------------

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
