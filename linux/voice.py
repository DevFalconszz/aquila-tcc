import os
import wave
import tempfile
import re
import asyncio
import sounddevice as sd
import soundfile as sf
from piper import PiperVoice

class AquilaVoice:
    def __init__(self):
        # Obtém o diretório onde o voice.py está localizado
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.model_path = os.path.join(self.base_dir, "dii_pt-BR.onnx")
        self.config_path = os.path.join(self.base_dir, "dii_pt-BR.onnx.json")
        self.is_speaking = False
        
        # Carrega o modelo Piper
        if os.path.exists(self.model_path):
            self.voice = PiperVoice.load(self.model_path, self.config_path)
        else:
            self.voice = None
            print(f"ERRO: Modelo de voz não encontrado em {self.model_path}")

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
        sd.stop()
        self.is_speaking = False

    async def speak(self, text):
        if not self.voice:
            print("DEBUG: Modelo de voz não carregado.")
            return

        cleaned_text = self.clean_text(text)
        if not cleaned_text:
            return

        self.is_speaking = True
        print(f"DEBUG: Gerando áudio para: {cleaned_text[:50]}...")
        
        # Usamos mkstemp para garantir um caminho único e seguro
        fd, temp_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)

        try:
            # 1. Gera o arquivo WAV usando Piper (Sincrono)
            with wave.open(temp_path, "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(self.voice.config.sample_rate)
                self.voice.synthesize(cleaned_text, wav_file)
            
            # VERIFICAÇÃO DE INTERRUPÇÃO: Se o usuário parou durante a síntese, não toca.
            if not self.is_speaking:
                print("DEBUG: Geração de áudio interrompida antes do play.")
                return

            # 2. Carrega o áudio usando soundfile
            data, fs = sf.read(temp_path)
            
            # 3. Toca o áudio usando sounddevice
            sd.play(data, fs)
            
            # 4. Aguarda o áudio terminar sem travar o loop async
            while sd.get_stream().active:
                await asyncio.sleep(0.1)
                if not self.is_speaking:
                    sd.stop()
                    break
                
        except Exception as e:
            print(f"DEBUG: Erro no speak: {e}")
        finally:
            self.is_speaking = False
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass

# Para teste rápido:
if __name__ == "__main__":
    v = AquilaVoice()
    asyncio.run(v.speak("Teste de áudio com a nova engine."))
