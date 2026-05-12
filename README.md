<p align="center">
  <img src="IMAGE.png" alt="Áquila IA Logo" width="250">
</p>

<div align="center">
<h1>Áquila — Assistente Inteligente de Suporte</h1>
</div>

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-UI-green?style=for-the-badge&logo=qt&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_AI-orange?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Em_Desenvolvimento-yellow?style=for-the-badge)

A **IA Áquila** é uma assistente virtual de suporte técnico inteligente, desenvolvida como projeto de TCC. Seu objetivo é facilitar a inclusão digital e o suporte a sistemas operacionais (Linux/Windows) através de uma interface humana, contextualizada e multimodal.

---

## 🌟 Diferenciais e Funcionalidades

- **🧠 RAG (Retrieval-Augmented Generation):** Respostas precisas baseadas em documentação técnica real, utilizando busca vetorial com ChromaDB.
- **👁️ Visão Computacional Multimodal:** A Áquila "vê" o que você vê. Ela captura sua tela, analisa o layout, ícones e erros usando o modelo **Moondream**.
- **🎙️ Interface por Voz:** Respostas sintetizadas por voz (TTS) para uma interação mais natural e acessível.
- **🎨 UX Fluida e Moderna:** Interface flutuante construída em PyQt6 com animações de deslizamento e esvanecer (fade-out) para notificações de captura.
- **🛡️ Privacidade Local:** Processamento de IA via **Ollama**, permitindo execução local com modelos de ponta.

---

## 🛠️ Stack Tecnológica

### **Núcleo de Inteligência**
- **LLM:** `qwen3-coder-next:cloud` (Ollama)
- **VLM (Vision):** `moondream` (Ollama)
- **Orquestração:** LangChain
- **Embeddings:** HuggingFace (`all-MiniLM-L6-v2`)

### **Interface e Gráficos**
- **GUI:** PyQt6
- **Animações:** QPropertyAnimation
- **Captura:** MSS & Pillow

### **Processamento de Dados**
- **Banco Vetorial:** ChromaDB
- **OCR:** PyTesseract

---

## 🚀 Como Executar

### Pré-requisitos
1. **Python 3.10 ou superior.**
2. **Ollama instalado** e rodando.
   ```bash
   ollama pull qwen2.5-coder # ou o modelo configurado
   ollama pull moondream
   ```
3. **Tesseract OCR** instalado no sistema.

### Instalação (Linux)

1. Clone o repositório:
   ```bash
   git clone https://github.com/DevFalconszz/aquila-tcc.git
   cd aquila-tcc
   ```
2. Execute o script de setup:
   ```bash
   cd linux
   chmod +x setup.sh
   ./setup.sh
   ```
3. Inicie a Áquila:
   ```bash
   python main.py
   ```

### Instalação (Windows)

1. Navegue até a pasta `windows`:
   ```cmd
   cd windows
   setup.bat
   ```
2. Inicie a Áquila:
   ```cmd
   start.bat
   ```

---

## 📂 Estrutura do Projeto

```text
├── linux/               # Versão otimizada para ambientes Linux
│   ├── brain.py        # Lógica de IA e RAG
│   ├── vision.py       # Captura e interpretação de tela
│   ├── voice.py        # Síntese de voz
│   └── main.py         # Interface PyQt6 e orquestração
├── windows/             # Versão compatibilizada para Windows
├── docs/                # Base de conhecimento (.txt/.md) para o RAG
└── chroma_db/           # Banco vetorial persistente
```

---

## 🤝 Contribuição

Este é um projeto acadêmico de TCC. Sugestões e feedbacks são bem-vindos!

1. Faça um **Fork** do projeto.
2. Crie uma **Branch** para sua modificação (`git checkout -b feature/nova-funcionalidade`).
3. Faça o **Commit** (`git commit -m 'Add: nova funcionalidade'`).
4. **Push** para a Branch (`git push origin feature/nova-funcionalidade`).
5. Abra um **Pull Request**.

---

## 📄 Licença

Distribuído sob a licença MIT. Veja `LICENSE` para mais informações.

---
<p align="center">Desenvolvido com ❤️ por <b>Patrick Vagetti</b></p>
