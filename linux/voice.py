import hashlib
import json
import os
import re
import shutil
import tempfile
import asyncio
import threading
import edge_tts
import miniaudio

class AquilaVoice:
    def __init__(self, voice="pt-BR-ThalitaNeural"):
        self.voice = voice
        self.is_speaking = False
        self._device = None

    @staticmethod
    def clean_text(text):
        text = re.sub(r'```.*?```', '[Codigo omitido da leitura]', text, flags=re.DOTALL)
        text = text.replace("*", "")
        text = re.sub(r'#+\s+', '', text)
        text = re.sub(r'(\d+)\.\s+', r'\1, ', text)
        text = text.replace("`", "")
        text = text.replace(">", "")
        text = text.replace("- ", ", ")
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
        return text.strip()

    def stop(self):
        self.is_speaking = False
        if self._device:
            try:
                self._device.stop()
            except:
                pass

    @staticmethod
    def _timings_path(cache_path):
        return cache_path + ".timings.json"

    @staticmethod
    def _text_hash(text):
        return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]

    def _save_cache(self, cache_path, audio_path, timings, text_hash):
        """Salva o audio gerado + timings das palavras para reuso futuro."""
        try:
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)
            shutil.copyfile(audio_path, cache_path)
            with open(self._timings_path(cache_path), "w") as f:
                json.dump({
                    "text_hash": text_hash,
                    "timings": [[t[0], int(t[1]), int(t[2])] for t in timings],
                }, f)
        except Exception:
            pass

    def _load_cached(self, cache_path, text_hash):
        """Retorna os timings cacheados se o cache for valido (mesmo texto).
        Retorna None se faltar, estiver corrompido ou for de outro texto."""
        try:
            with open(self._timings_path(cache_path)) as f:
                data = json.load(f)
            if data.get("text_hash") != text_hash:
                return None
            return [tuple(t) for t in data.get("timings", [])]
        except Exception:
            return None

    async def speak(self, text, on_start=None, cache_path=None):
        """Sintetiza e toca 'text'.

        Se 'cache_path' for informado e o arquivo ja existir, toca o audio
        pre-gerado (sem chamar o TTS), usando os timings cacheados.
        """
        cleaned = self.clean_text(text)
        if not cleaned:
            return []

        self.is_speaking = True
        text_hash = self._text_hash(cleaned)

        done = threading.Event()

        class _TrackedGen:
            def __init__(self, gen):
                self.gen = gen
            def __next__(self):
                return next(self.gen)
            def send(self, v):
                try:
                    return self.gen.send(v)
                except StopIteration:
                    done.set()
                    raise

        timings = []
        path = None
        try:
            cached = self._load_cached(cache_path, text_hash) if cache_path else None
            if cached is not None:
                # Audio pre-gerado: pula a sintese e usa os timings cacheados
                timings = cached
                path = cache_path
            else:
                fd, path = tempfile.mkstemp(suffix=".mp3")
                os.close(fd)
                audio_chunks = []

                communicate = edge_tts.Communicate(
                    cleaned, self.voice, boundary="WordBoundary"
                )

                async for chunk in communicate.stream():
                    if not self.is_speaking:
                        break
                    t = chunk["type"]
                    if t == "WordBoundary":
                        offset_ms = chunk["offset"] // 10000
                        duration_ms = chunk["duration"] // 10000
                        timings.append((chunk["text"], offset_ms, offset_ms + duration_ms))
                    elif t == "audio":
                        audio_chunks.append(chunk["data"])

                if not self.is_speaking or not audio_chunks:
                    try:
                        os.unlink(path)
                    except Exception:
                        pass
                    return []

                with open(path, "wb") as f:
                    for c in audio_chunks:
                        f.write(c)

                if cache_path:
                    self._save_cache(cache_path, path, timings, text_hash)

            gen = _TrackedGen(miniaudio.stream_file(path))
            next(gen)
            device = miniaudio.PlaybackDevice()
            self._device = device
            device.start(gen)

            if on_start:
                on_start(timings)

            while self.is_speaking and not done.is_set():
                await asyncio.sleep(0.1)

            await asyncio.sleep(0.3)

            try:
                device.stop()
            except Exception:
                pass
            # So limpa a referencia se ainda for o nosso device (evita
            # desfazer um device de outra reproducao que ja tenha comecado).
            if self._device is device:
                self._device = None

            return timings
        except asyncio.CancelledError:
            return []
        except Exception:
            return []
        finally:
            if path and path != cache_path:
                try:
                    os.unlink(path)
                except Exception:
                    pass
