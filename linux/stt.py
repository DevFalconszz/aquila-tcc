"""
Modulo de reconhecimento de fala (Speech-to-Text) usando faster-whisper,
mais um gravador de audio via sounddevice para push-to-talk.

Dependencias:
    pip install faster-whisper sounddevice
"""

import threading

import numpy as np

class AquilaSTT:
    """Reconhecimento de fala local via faster-whisper (CPU)."""

    def __init__(self, model_size="base", language="pt"):
        self.model_size = model_size
        self.language = language
        self.model = None
        self._load_error = None

    def load(self):
        if self.model is None and self._load_error is None:
            try:
                from faster_whisper import WhisperModel
                self.model = WhisperModel(
                    self.model_size, device="cpu", compute_type="int8"
                )
            except Exception as e:
                self._load_error = str(e)
                self.model = None
        return self

    def is_ready(self):
        return self.model is not None

    def transcribe(self, audio, language=None):
        """audio: np.ndarray float32 mono 16kHz. Retorna o texto transcrito."""
        lang = language or self.language
        if self.model is None:
            self.load()
            if self.model is None:
                raise RuntimeError(f"Modelo de voz indisponivel: {self._load_error}")
        audio = np.asarray(audio, dtype=np.float32)
        if audio.ndim > 1:
            audio = audio.flatten()
        # vad_filter=False: em gravacoes push-to-talk curtas o VAD pode
        # descartar tudo (microfone baixo), resultando em transcricao vazia.
        segments, _info = self.model.transcribe(
            audio, language=lang, beam_size=1, vad_filter=False, without_timestamps=True
        )
        return "".join(seg.text for seg in segments).strip()


class AudioRecorder:
    """Grava audio da entrada padrao (microfone) em buffer de memoria.

    Thread-safe: o callback do sounddevice roda em thread propria e o
    buffer e protegido por lock, permitindo leitura por outras threads
    (transcricao parcial em background).
    """

    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self._lock = threading.Lock()
        self._frames = []
        self._stream = None
        self._recording = False

    def start(self):
        import sounddevice as sd
        with self._lock:
            self._frames = []
            self._recording = True

        def callback(indata, frames, time, status):
            if self._recording:
                with self._lock:
                    self._frames.append(indata.copy())

        self._stream = sd.InputStream(
            samplerate=self.sample_rate, channels=1, dtype="float32", callback=callback
        )
        self._stream.start()

    def stop(self):
        with self._lock:
            self._recording = False
        if self._stream is not None:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:
                pass
            self._stream = None

    def has_audio(self):
        with self._lock:
            return len(self._frames) > 0

    def get_audio(self):
        with self._lock:
            if not self._frames:
                return np.zeros(0, dtype=np.float32)
            data = np.concatenate(self._frames, axis=0).flatten()
        return data

    def get_audio_from(self, start_frame):
        """Retorna (audio a partir do frame start_frame, total de frames)."""
        with self._lock:
            total = len(self._frames)
            if start_frame >= total:
                return np.zeros(0, dtype=np.float32), total
            data = np.concatenate(self._frames[start_frame:], axis=0).flatten()
        return data, total

    def duration(self):
        return len(self.get_audio()) / self.sample_rate

    def rms(self):
        """Energia media do audio capturado (0 = silencio / microfone mudo)."""
        audio = self.get_audio()
        if audio.size == 0:
            return 0.0
        return float(np.sqrt(np.mean(audio ** 2)))
