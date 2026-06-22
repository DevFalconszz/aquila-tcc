#!/usr/bin/env bash

# ──────────────────────────────────────────────
#  Aquila IA — Inicializador Linux
#  Baixa dependencias e inicia o assistente
# ──────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Cores via tput
BOLD=$(tput bold 2>/dev/null || echo '')
CYAN=$(tput setaf 6 2>/dev/null || echo '')
BLUE=$(tput setaf 4 2>/dev/null || echo '')
GREEN=$(tput setaf 2 2>/dev/null || echo '')
YELLOW=$(tput setaf 3 2>/dev/null || echo '')
RED=$(tput setaf 1 2>/dev/null || echo '')
RESET=$(tput sgr0 2>/dev/null || echo '')

echo ""
echo "${CYAN}${BOLD}    █████╗  ██████╗ ██╗   ██╗██╗██╗      █████╗     ██╗ █████╗ ${RESET}"
echo "${CYAN}${BOLD}   ██╔══██╗██╔═══██╗██║   ██║██║██║     ██╔══██╗    ██║██╔══██╗${RESET}"
echo "${CYAN}${BOLD}   ███████║██║   ██║██║   ██║██║██║     ███████║    ██║███████║${RESET}"
echo "${CYAN}${BOLD}   ██╔══██║██║▄▄ ██║██║   ██║██║██║     ██╔══██║    ██║██╔══██║${RESET}"
echo "${CYAN}${BOLD}   ██║  ██║╚██████╔╝╚██████╔╝██║███████╗██║  ██║    ██║██║  ██║${RESET}"
echo "${CYAN}${BOLD}   ╚═╝  ╚═╝ ╚══▀▀═╝  ╚═════╝ ╚═╝╚══════╝╚═╝  ╚═╝    ╚═╝╚═╝  ╚═╝${RESET}"
echo "${BLUE}   ──────────────────────────────────────────────────────────────────────${RESET}"
echo "${GREEN}   Versao 1.1.0   Motor: OpenCode Zen   Voz: Edge TTS (Thalita)${RESET}"
echo "${GREEN}   Visao: EasyOCR + BLIP   Ambiente: Linux${RESET}"
echo ""

# ── Verificar Python ──
if ! command -v python3 &>/dev/null; then
    echo "${RED}[ERRO] Python 3 nao encontrado. Instale com:${RESET}"
    echo "  sudo apt install python3 python3-pip"
    exit 1
fi

PYTHON=$(command -v python3)
echo "${BLUE}[INFO]${RESET} Python: $($PYTHON --version)"

# ── Mirror Tsinghua (rede do laboratorio) ──
PIP_ARGS="--break-system-packages -i https://pypi.tuna.tsinghua.edu.cn/simple/ --trusted-host pypi.tuna.tsinghua.edu.cn"
PIP_ARGS_FALLBACK="--break-system-packages"

# ── pip ──
if ! command -v pip3 &>/dev/null; then
    echo "${YELLOW}[AVISO]${RESET} Instalando pip..."
    sudo apt install -y python3-pip
fi

# ── Dependencias do sistema ──
echo "${BLUE}[...]${RESET} Verificando dependencias do sistema..."
MISSING=""
for pkg in libegl1 libgl1 libxkbcommon0 libfontconfig1; do
    if ! dpkg -s "$pkg" &>/dev/null 2>&1; then
        MISSING="$MISSING $pkg"
    fi
done
if [ -n "$MISSING" ]; then
    echo "${YELLOW}[AVISO]${RESET} Instalando dependencias do sistema:$MISSING"
    sudo apt install -y $MISSING
fi

# ── Dependencias Python ──
echo "${BLUE}[...]${RESET} Instalando dependencias Python..."
$PYTHON -m pip install --upgrade pip --quiet $PIP_ARGS 2>/dev/null || true

BASE_PKGS="PyQt6 markdown rich edge-tts miniaudio pillow mss easyocr langchain-community langchain-chroma chromadb ollama requests keyboard sentencepiece"
if ! $PYTHON -m pip install $PIP_ARGS $BASE_PKGS; then
    echo "${YELLOW}[AVISO]${RESET} Tentando sem mirror Tsinghua..."
    if ! $PYTHON -m pip install $PIP_ARGS_FALLBACK $BASE_PKGS; then
        echo "${YELLOW}[AVISO]${RESET} Tentando com pip padrao..."
        $PYTHON -m pip install $BASE_PKGS || {
            echo "${RED}[ERRO]${RESET} Falha ao instalar dependencias."
            echo "  Tente: python3 -m venv venv && source venv/bin/activate && pip install $BASE_PKGS"
            exit 1
        }
    fi
fi

# ── Visao (torch + transformers, opcional) ──
echo ""
echo "${YELLOW}  Deseja instalar suporte a VISAO (torch + transformers)?${RESET}"
echo "${YELLOW}  (~1.5 GB, necessario para ler a tela) [s/N]${RESET}"
read -r VISAO_CHOICE
if [ "$VISAO_CHOICE" = "s" ] || [ "$VISAO_CHOICE" = "S" ]; then
    echo "${BLUE}[...]${RESET} Instalando torch e transformers..."
    $PYTHON -m pip install $PIP_ARGS torch transformers || \
    $PYTHON -m pip install $PIP_ARGS_FALLBACK torch transformers || \
    $PYTHON -m pip install torch transformers
    echo "${GREEN}[OK]${RESET} Visao instalada."
fi

echo "${GREEN}[OK]${RESET} Dependencias OK."

# ── Detectar ambiente grafico ──
if [ -z "$DISPLAY" ] && [ -z "$WAYLAND_DISPLAY" ]; then
    echo "${YELLOW}[AVISO]${RESET} Nenhum servidor grafico detectado."
fi

# ── Iniciar ──
echo ""
echo "${GREEN}  Iniciando Aquila IA...${RESET}"
cd "$SCRIPT_DIR/linux"
exec $PYTHON main.py
