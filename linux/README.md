# Áquila IA - Assistente Inteligente (Versão Linux)

Este é o protótipo da Áquila, uma assistente desenvolvida em Python para suporte ao usuário, com capacidades de visão (OCR), voz (TTS) e inteligência local (Ollama).

## Requisitos do Sistema
- **Ollama**: Instalado e rodando (`ollama serve`).
- **Tesseract OCR**: Instalado no sistema (`sudo apt install tesseract-ocr tesseract-ocr-por`).
- **PortAudio**: Biblioteca de áudio necessária para entrada/saída de som (`sudo apt install libportaudio2`).
- **Python 3.10+**.

## Como rodar
1. Entre na pasta linux: `cd linux`
2. Ative o ambiente virtual: `source .venv/bin/activate`
3. Instale as dependências (se não tiver feito): `pip install -r requirements.txt`
4. Inicie a Áquila: `python main.py`

## Funcionalidades
- **Chat Flutuante**: Fixado no canto inferior direito.
- **RAG**: Coloque documentos em `linux/docs/` para que a IA os utilize como base de conhecimento.
- **OCR Contextual**: A IA lê o que está na sua tela para ajudar melhor.
- **Voz Feminina**: Respostas faladas automaticamente.
