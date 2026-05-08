#!/bin/bash

# --- Áquila IA: Automated Setup Script (Linux) ---
# Este script automatiza a instalação de dependências do sistema e do Python.

set -e # Aborta em caso de erro

# Cores para o terminal
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # Sem cor

echo -e "${CYAN}====================================================${NC}"
echo -e "${CYAN}          ÁQUILA IA - INSTALAÇÃO AUTOMATIZADA       ${NC}"
echo -e "${CYAN}====================================================${NC}"

# 1. Verificar dependências de sistema (SUDO necessário)
echo -e "\n${YELLOW}[1/4] Instalando dependências do sistema (requer sudo)...${NC}"
sudo apt update
sudo apt install -y \
    python3-pip \
    python3-venv \
    python3-dev \
    libportaudio2 \
    portaudio19-dev \
    libsndfile1 \
    tesseract-ocr \
    tesseract-ocr-por \
    libasound2-dev \
    ffmpeg

# 2. Criar e configurar Ambiente Virtual (venv)
echo -e "\n${YELLOW}[2/4] Criando ambiente virtual Python (venv)...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✔ Ambiente venv criado com sucesso.${NC}"
else
    echo -e "${CYAN}ℹ venv já existe, pulando criação.${NC}"
fi

# 3. Instalar requisitos do Python
echo -e "\n${YELLOW}[3/4] Instalando dependências do Python...${NC}"
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 4. Finalização
echo -e "\n${YELLOW}[4/4] Verificando instalação...${NC}"
if [ -f "main.py" ]; then
    echo -e "${GREEN}✔ Instalação concluída com sucesso!${NC}"
    echo -e "\n${CYAN}Para iniciar a Áquila, use:${NC}"
    echo -e "   source venv/bin/activate"
    echo -e "   python main.py"
else
    echo -e "${RED}✖ Erro: main.py não encontrado na pasta atual.${NC}"
fi

echo -e "${CYAN}====================================================${NC}"
