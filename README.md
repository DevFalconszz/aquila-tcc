```text
    █████╗  ██████╗ ██╗   ██╗██╗██╗      █████╗     ██╗ █████╗ 
   ██╔══██╗██╔═══██╗██║   ██║██║██║     ██╔══██╗    ██║██╔══██╗
   ███████║██║   ██║██║   ██║██║██║     ███████║    ██║███████║
   ██╔══██║██║▄▄ ██║██║   ██║██║██║     ██╔══██║    ██║██╔══██║
   ██║  ██║╚██████╔╝╚██████╔╝██║███████╗██║  ██║    ██║██║  ██║
   ╚═╝  ╚═╝ ╚══▀▀═╝  ╚═════╝ ╚═╝╚══════╝╚═╝  ╚═╝    ╚═╝╚═╝  ╚═╝
```

# Áquila IA - Assistente Inteligente Multiplataforma

A **Áquila IA** é uma assistente virtual inteligente multiplataforma, projetada para oferecer suporte avançado tanto em ambientes **Linux (Ubuntu)** quanto **Windows**. O projeto atua em duas frentes distintas, otimizando a experiência do usuário de acordo com o sistema operacional utilizado.

## 🚀 Funcionalidades Multiplataforma

- **Inteligência Híbrida:** Utiliza o `qwen3-coder-next:cloud` para raciocínio lógico e o `moondream` para análise visual (OCR + Visão).
- **Análise de Intenção:** Detecta automaticamente se o usuário precisa de ajuda visual ou apenas textual, economizando recursos.
- **Feedback Visual Dinâmico:** Efeito de flash na tela ao capturar imagens para análise.
- **Interface Moderna:** UI em PyQt6 com suporte a renderização de Markdown e animações de processamento.
- **RAG Local:** Base de conhecimento personalizada via arquivos em `docs/`.

## 🛠️ Requisitos do Sistema

- **Ollama:** Servidor local rodando.
- **Tesseract OCR:** Instalado e configurado no PATH do sistema.
- **Python 3.10+**.

### Instalação rápida:
- **Linux:** `sudo apt install tesseract-ocr tesseract-ocr-por`
- **Windows:** Instalar via executável do Tesseract e adicionar ao PATH.

## ⚙️ Estrutura do Projeto

O repositório está organizado em duas frentes principais:

- `/linux`: Ambiente otimizado para distribuições baseadas em Ubuntu/Debian.
- `/windows`: Versão adaptada para o ecossistema Windows (Caminhos de arquivos, TTS nativo opcional, etc).

## 🏃 Como Rodar (Geral)

1. **Escolha sua plataforma:** `cd linux` ou `cd windows`.
2. **Crie seu ambiente virtual:** `python -m venv venv`.
3. **Instale as dependências:** `pip install -r requirements.txt`.
4. **Execute:** `python main.py`.

---
**Desenvolvedor:** Patrick Vagetti  
**Versão:** 1.0.0-PROTOTYPE  
**Frentes:** Linux & Windows
