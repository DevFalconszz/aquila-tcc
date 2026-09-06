"""
Modulo de reconhecimento de fala (Speech-to-Text) via Google.

Usa a biblioteca SpeechRecognition com o reconhecedor do Google
(recognize_google): gratuito, sem chave de API e sem modelo local.
Rapido e leve - nao depende de faster-whisper nem de binario FLAC
externo (a biblioteca ja embute o conversor para Linux/Windows).

Dependencias:
    pip install SpeechRecognition sounddevice
"""

import threading

import numpy as np

try:
    import speech_recognition as sr
except ImportError:
    sr = None

# Aliases seguros para o main.py: mesmo sem a biblioteca instalada, os
# `except` continuam validos (caem em RuntimeError generico).
UnknownValueError = sr.UnknownValueError if sr is not None else RuntimeError
RequestError = sr.RequestError if sr is not None else RuntimeError


class AquilaSTT:
    """Reconhecimento de fala na nuvem via Google (recognize_google)."""

    # Tempo maximo de espera pela resposta do Google (evita travar a thread).
    REQUEST_TIMEOUT = 8

    def __init__(self, language="pt-BR"):
        self.language = language
        self._load_error = None
        self._recognizer = None
        if sr is None:
            self._load_error = "biblioteca 'SpeechRecognition' nao instalada"
            return
        try:
            self._recognizer = sr.Recognizer()
            self._recognizer.operation_timeout = self.REQUEST_TIMEOUT
        except Exception as e:
            self._load_error = str(e)

    def load(self):
        """Compatibilidade: nao ha modelo local para carregar (STT e na nuvem)."""
        return self

    def is_ready(self):
        return self._recognizer is not None

    # Sinal minimo considerado "voz" (RMS). O app descarta abaixo disso.
    # Microfones de headset costumam entregar sinal fraco (RMS ~0.005-0.01),
    # entao o limiar e mantido baixo.
    MIN_RMS = 0.0015

    def _normalize(self, audio):
        """Aplica ganho automatico para amplificar microfones com sinal fraco.

        Muitos headset tem sinal com RMS ~0.005-0.01 (mais de 10x mais fraco
        que um microfone normal). Escalar proporcionalmente ao pico garante que
        o Google receba audio audivel sem distorcer silencio.
        """
        peak = float(np.max(np.abs(audio)))
        if peak < 1e-6:
            return audio
        target = 0.8
        gain = min(target / peak, 8.0)  # amplifica no maximo 8x
        return audio * gain

    def transcribe(self, audio, language=None):
        """audio: np.ndarray float32 mono 16kHz. Retorna o texto transcrito.

        Lanca UnknownValueError se o Google nao entender o audio e
        RequestError se houver problema de rede/quota/limite.
        """
        if self._recognizer is None:
            raise RuntimeError(f"STT indisponivel: {self._load_error}")
        audio = np.asarray(audio, dtype=np.float32).flatten()
        if audio.size == 0:
            raise RuntimeError("Sem audio para transcrever.")
        # Float32 [-1,1] -> PCM 16-bit (formato esperado pelo Google).
        # O ganho automatico compensa microfones com sinal fraco.
        pcm16 = (np.clip(self._normalize(audio), -1.0, 1.0) * 32767.0).astype(np.int16)
        data = sr.AudioData(pcm16.tobytes(), sample_rate=16000, sample_width=2)
        return self._recognizer.recognize_google(
            data, language=language or self.language
        ).strip()


class AudioRecorder:
    """Grava audio da entrada padrao (microfone) em buffer de memoria.

    Thread-safe: o callback do sounddevice roda em thread propria e o
    buffer e protegido por lock, permitindo leitura por outras threads.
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

    def duration(self):
        return len(self.get_audio()) / self.sample_rate

    def rms(self):
        """Energia media do audio capturado (0 = silencio / microfone mudo)."""
        audio = self.get_audio()
        if audio.size == 0:
            return 0.0
        return float(np.sqrt(np.mean(audio ** 2)))
