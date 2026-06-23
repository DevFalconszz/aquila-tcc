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

    def clean_text(self, text):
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

    async def speak(self, text):
        cleaned = self.clean_text(text)
        if not cleaned:
            return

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

        try:
            communicate = edge_tts.Communicate(cleaned, self.voice)
            await communicate.save(path)

            if not self.is_speaking:
                return

            gen = _TrackedGen(miniaudio.stream_file(path))
            next(gen)
            self._device = miniaudio.PlaybackDevice()
            self._device.start(gen)

            while self.is_speaking and not done.is_set():
                await asyncio.sleep(0.1)

            await asyncio.sleep(0.3)

            try:
                self._device.stop()
            except:
                pass
            self._device = None
        except asyncio.CancelledError:
            pass
        except Exception:
            pass
        finally:
            try:
                os.unlink(path)
            except:
                pass
