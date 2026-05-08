import os
import sounddevice as sd
import numpy as np
from piper import PiperVoice
import tempfile
import wave

def test_piper_female():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(base_dir, "dii_pt-BR.onnx")
    config_path = os.path.join(base_dir, "dii_pt-BR.onnx.json")
    
    if not os.path.exists(model_path):
        print(f"Erro: Modelo não encontrado em {model_path}")
        return

    print("Carregando voz feminina (Dii - OpenVoiceOS)...")
    voice = PiperVoice.load(model_path, config_path)
    
    text = "Olá Patrick! Eu sou a Áquila. Esta é a minha nova voz, muito mais suave e feminina para o nosso projeto. O que você achou?"
    print(f"Gerando áudio: {text}")
    
    # Usar um arquivo temporário real que o Piper possa manipular
    temp_wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    temp_wav_path = temp_wav.name
    temp_wav.close()

    try:
        with wave.open(temp_wav_path, "wb") as wav_file:
            # Configurar o cabeçalho ANTES de passar para o synthesize
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(voice.config.sample_rate)
            voice.synthesize(text, wav_file)
        
        print("Reproduzindo áudio...")
        import soundfile as sf
        data, fs = sf.read(temp_wav_path)
        sd.play(data, fs)
        sd.wait()
    finally:
        if os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
    
    print("Teste concluído!")

if __name__ == "__main__":
    test_piper_female()
