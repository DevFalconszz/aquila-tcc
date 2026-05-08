import os
import re
import asyncio
import pygame
import edge_tts
import tempfile

class AquilaVoice:
    def __init__(self, voice="pt-BR-ThalitaNeural"):
        self.voice = voice
        self.is_speaking = False
        # Inicializa o mixer apenas se não estiver inicializado
        if not pygame.mixer.get_init():
            pygame.mixer.init()

    def clean_text(self, text):
        """Limpa o texto para uma fala mais natural, removendo artefatos de markdown."""
        # Remove blocos de código (não faz sentido ler código fonte)
        text = re.sub(r'```.*?```', '[Código omitido da leitura]', text, flags=re.DOTALL)
        
        # Remove asteriscos (negrito/itálico)
        text = text.replace("*", "")
        
        # Remove hashtags de títulos
        text = re.sub(r'#+\s+', '', text)
        
        # Melhora a leitura de listas: muda "1." para apenas o número ou remove
        text = re.sub(r'(\d+)\.\s+', r'\1, ', text)
        
        # Remove outros símbolos comuns de markdown
        text = text.replace("`", "")
        text = text.replace(">", "")
        text = text.replace("- ", ", ")
        
        # Remove links
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
        
        return text.strip()

    def stop(self):
        """Interrompe a fala atual."""
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
        pygame.mixer.music.unload()
        self.is_speaking = False

    async def speak(self, text):
        """Converte texto em fala e reproduz de forma assíncrona."""
        cleaned_text = self.clean_text(text)
        if not cleaned_text:
            return

        self.is_speaking = True
        
        # Cria um arquivo temporário único
        fd, temp_path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)

        try:
            # 1. Gera o áudio via Edge TTS (rápido e online)
            communicate = edge_tts.Communicate(cleaned_text, self.voice)
            await communicate.save(temp_path)

            # Verificação de interrupção
            if not self.is_speaking:
                return

            # 2. Carrega e reproduz o áudio
            pygame.mixer.music.load(temp_path)
            pygame.mixer.music.play()

            # 3. Aguarda o término da reprodução sem bloquear o loop
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.1)
                if not self.is_speaking:
                    pygame.mixer.music.stop()
                    break
        
        except Exception as e:
            print(f"DEBUG: Erro no speak: {e}")
        
        finally:
            self.stop()
            # Garante a remoção do arquivo temporário
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass

# Para teste rápido:
if __name__ == "__main__":
    v = AquilaVoice()
    asyncio.run(v.speak("Olá! Voltamos para a voz da Thalita no Edge TTS para maior rapidez."))
