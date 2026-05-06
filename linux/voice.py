import asyncio
import edge_tts
import os
import pygame

class AquilaVoice:
    def __init__(self, voice="pt-BR-FranciscaNeural"):
        self.voice = voice
        self.output_file = "response.mp3"
        pygame.mixer.init()

    def stop(self):
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
        pygame.mixer.music.unload()
        if os.path.exists(self.output_file):
            try:
                os.remove(self.output_file)
            except:
                pass

    async def speak(self, text):
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(self.output_file)
        
        pygame.mixer.music.load(self.output_file)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
        
        self.stop()

# Para teste rápido:
# if __name__ == "__main__":
#     v = AquilaVoice()
#     asyncio.run(v.speak("Olá, eu sou a Áquila, sua assistente inteligente."))
