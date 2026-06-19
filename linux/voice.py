import os
import re
import asyncio
import edge_tts
import tempfile
import miniaudio

class AquilaVoice:
    def __init__(self, voice="pt-BR-ThalitaNeural"):
        self.voice = voice
        self.is_speaking = False
        self._device = None
        self._generator = None

    def clean_text(self, text):
        text = re.sub(r'```.*?```', '[Código omitido da leitura]', text, flags=re.DOTALL)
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
        if self._generator:
            try:
                self._generator.close()
            except:
                pass

    async def speak(self, text):
        cleaned_text = self.clean_text(text)
        if not cleaned_text:
            return

        self.is_speaking = True
        fd, temp_path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)

        try:
            communicate = edge_tts.Communicate(cleaned_text, self.voice)
            await communicate.save(temp_path)

            if not self.is_speaking:
                return

            info = miniaudio.get_file_info(temp_path)
            duration = info.num_frames / info.sample_rate

            self._generator = miniaudio.stream_file(temp_path)
            next(self._generator)

            self._device = miniaudio.PlaybackDevice()
            self._device.start(self._generator)

            slept = 0.0
            while slept < duration:
                await asyncio.sleep(0.1)
                slept += 0.1
                if not self.is_speaking:
                    self._device.stop()
                    break

            self._device.stop()
            self._generator.close()
            self._generator = None

        except Exception as e:
            print(f"DEBUG: Erro no speak: {e}")

        finally:
            self.stop()
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass

# Para teste rápido:
if __name__ == "__main__":
    v = AquilaVoice()
    asyncio.run(v.speak("Olá! Voltamos para a voz da Thalita no Edge TTS para maior rapidez."))
