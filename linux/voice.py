import os
import re
import asyncio
import queue
import time
import edge_tts
import miniaudio
import numpy as np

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
        pcm_queue = queue.Queue(maxsize=20)

        # Producer: baixa do edge-tts e decodifica cada chunk
        async def producer():
            communicate = edge_tts.Communicate(cleaned, self.voice)
            async for chunk in communicate.stream():
                if not self.is_speaking:
                    break
                if chunk["type"] == "audio":
                    try:
                        decoded = miniaudio.decode(chunk["data"], miniaudio.FileFormat.MP3)
                        pcm_queue.put(decoded.samples)
                    except Exception:
                        pass
            pcm_queue.put(None)

        prod = asyncio.create_task(producer())

        # Espera o primeiro chunk
        first = None
        for _ in range(300):
            try:
                first = pcm_queue.get(timeout=0.1)
                break
            except queue.Empty:
                continue

        if first is None or not self.is_speaking:
            return

        # Generator que toca os chunks assim que chegam
        def gen():
            yield first
            while self.is_speaking:
                try:
                    chunk = pcm_queue.get(timeout=0.1)
                    if chunk is None:
                        break
                    yield chunk
                except queue.Empty:
                    continue

        self._device = miniaudio.PlaybackDevice()
        self._device.start(gen())

        # Aguarda o produtor terminar
        await prod

        # Drena o queue
        while self.is_speaking:
            try:
                chunk = pcm_queue.get(timeout=0.5)
                if chunk is None:
                    break
            except queue.Empty:
                break

        try:
            self._device.stop()
        except:
            pass
        self._device = None
