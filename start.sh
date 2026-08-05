#!/usr/bin/env bash

# ──────────────────────────────────────────────
#  Aquila IA — Inicializador Linux
#  Baixa dependencias e inicia o assistente
# ──────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Cores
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
    echo "${RED}[ERRO]${RESET} Python 3 nao encontrado. Instale com:"
    echo "  sudo apt install python3 python3-pip"
    exit 1
fi
PYTHON=$(command -v python3)
echo "${BLUE}[INFO]${RESET} Python: $($PYTHON --version)"

# ── Mirror Tsinghua ──
PIP_ARGS="--break-system-packages -i https://pypi.tuna.tsinghua.edu.cn/simple/ --trusted-host pypi.tuna.tsinghua.edu.cn"
PIP_ARGS_FALLBACK="--break-system-packages"

# ── pip ──
if ! command -v pip3 &>/dev/null; then
    echo "${YELLOW}[AVISO]${RESET} Instalando pip..."
    sudo apt install -y python3-pip
fi

# ── Funcao: verifica se um pacote Python ja esta instalado ──
_pip_installed() {
    $PYTHON -c "import $1" 2>/dev/null
}

# ── Funcao: instala pacotes apenas se faltarem (um a um) ──
# Sempre passa --break-system-packages para nao esbarrar no PEP 668.
_pip_ensure() {
    local failed=""
    for pkg in "$@"; do
        # extrai o nome base (ex: "PyQt6" de "PyQt6", "langchain-community" vira "langchain_community")
        mod=$(echo "$pkg" | tr '-' '_')
        if _pip_installed "$mod" 2>/dev/null; then
            continue
        fi
        echo "${BLUE}[...]${RESET} Instalando: $pkg"
        if $PYTHON -m pip install $PIP_ARGS "$pkg" >/dev/null 2>&1; then
            continue
        fi
        # Tentativa sem o mirror (mostra o erro real se falhar)
        if $PYTHON -m pip install $PIP_ARGS_FALLBACK "$pkg"; then
            continue
        fi
        # pynput depende do evdev, que as vezes falha ao compilar do fonte.
        # Se o pip nao conseguir, usa o python3-evdev empacotado pelo apt e tenta de novo.
        if [ "$pkg" = "pynput" ]; then
            echo "${YELLOW}[AVISO]${RESET} pynput falhou no pip; instalando python3-evdev via apt e tentando de novo..."
            if sudo apt install -y python3-evdev >/dev/null 2>&1 \
               && $PYTHON -m pip install $PIP_ARGS "$pkg" >/dev/null 2>&1; then
                continue
            fi
            echo "${YELLOW}[AVISO]${RESET} Nova tentativa do pynput (sem mirror, mostrando o erro):"
            if $PYTHON -m pip install $PIP_ARGS_FALLBACK "$pkg"; then
                continue
            fi
        fi
        echo "${RED}[ERRO]${RESET} Falha ao instalar: $pkg"
        failed="$failed $pkg"
    done
    if [ -n "$failed" ]; then
        echo "${RED}[ERRO]${RESET} Pacotes nao instalados:$failed"
        return 1
    fi
}

# ── Dependencias do sistema (verificadas a cada execucao; apt roda so se faltar) ──
# Sempre roda para nao ficar preso a um marcador antigo quando a lista muda.
# python3-dev e essencial para compilar o evdev (dependencia do pynput).
echo "${BLUE}[...]${RESET} Verificando dependencias do sistema..."
MISSING=""
for pkg in libegl1 libgl1 libxkbcommon0 libfontconfig1 python3-evdev build-essential python3-dev linux-libc-dev; do
    if ! dpkg -s "$pkg" &>/dev/null 2>&1; then
        MISSING="$MISSING $pkg"
    fi
done
if [ -n "$MISSING" ]; then
    echo "${YELLOW}[AVISO]${RESET} Instalando:$MISSING"
    sudo apt install -y $MISSING
fi

# ── Dependencias Python ──
echo "${BLUE}[...]${RESET} Verificando dependencias Python..."
$PYTHON -m pip install --upgrade pip --quiet $PIP_ARGS 2>/dev/null || true

BASE_PKGS="PyQt6 markdown rich edge-tts miniaudio pillow mss easyocr langchain_community langchain_chroma chromadb ollama requests keyboard sentencepiece faster-whisper pynput sounddevice"
_pip_ensure $BASE_PKGS || exit 1

# ── Visao (torch + transformers, opcional) ──
if ! _pip_installed "torch" 2>/dev/null || ! _pip_installed "transformers" 2>/dev/null; then
    echo ""
    echo "${YELLOW}  Deseja instalar suporte a VISAO (torch + transformers)?${RESET}"
    echo "${YELLOW}  (~1.5 GB, necessario para ler a tela) [s/N]${RESET}"
    read -r VISAO_CHOICE
    if [ "$VISAO_CHOICE" = "s" ] || [ "$VISAO_CHOICE" = "S" ]; then
        echo "${BLUE}[...]${RESET} Instalando torch e transformers..."
        _pip_ensure "torch" "transformers"
        echo "${GREEN}[OK]${RESET} Visao instalada."
    fi
else
    echo "${GREEN}[OK]${RESET} Visao ja instalada."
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
