import os
import re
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

    async def speak(self, text, on_start=None):
        cleaned = self.clean_text(text)
        if not cleaned:
            return []

        self.is_speaking = True

        fd, path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)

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

        word_timings = []
        audio_chunks = []

        try:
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
                    word_timings.append((chunk["text"], offset_ms, offset_ms + duration_ms))
                elif t == "audio":
                    audio_chunks.append(chunk["data"])

            if not self.is_speaking or not audio_chunks:
                try:
                    os.unlink(path)
                except:
                    pass
                return []

            with open(path, "wb") as f:
                for c in audio_chunks:
                    f.write(c)

            gen = _TrackedGen(miniaudio.stream_file(path))
            next(gen)
            self._device = miniaudio.PlaybackDevice()
            self._device.start(gen)

            if on_start:
                on_start(word_timings)

            while self.is_speaking and not done.is_set():
                await asyncio.sleep(0.1)

            await asyncio.sleep(0.3)

            try:
                self._device.stop()
            except:
                pass
            self._device = None

            return word_timings
        except asyncio.CancelledError:
            return []
        except Exception:
            return []
        finally:
            try:
                os.unlink(path)
            except:
                pass
