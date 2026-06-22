#!/usr/bin/env bash

# ──────────────────────────────────────────────
#  Áquila IA — Inicializador Linux
#  Baixa dependências e inicia o assistente
# ──────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo "    █████╗  ██████╗ ██╗   ██╗██╗██╗      █████╗     ██╗ █████╗ "
echo "   ██╔══██╗██╔═══██╗██║   ██║██║██║     ██╔══██╗    ██║██╔══██╗"
echo "   ███████║██║   ██║██║   ██║██║██║     ███████║    ██║███████║"
echo "   ██╔══██║██║▄▄ ██║██║   ██║██║██║     ██╔══██║    ██║██╔══██║"
echo "   ██║  ██║╚██████╔╝╚██████╔╝██║███████╗██║  ██║    ██║██║  ██║"
echo "   ╚═╝  ╚═╝ ╚══▀▀═╝  ╚═════╝ ╚═╝╚══════╝╚═╝  ╚═╝    ╚═╝╚═╝  ╚═╝"
echo "   ─────────────────────────────────────────────────────────────"
echo "   Versao 1.1.0   Motor: OpenCode Zen   Voz: Edge TTS (Thalita)"
echo "   Visao: EasyOCR + BLIP   Ambiente: Linux"
echo ""

# ── Verificar Python ──
if ! command -v python3 &>/dev/null; then
    echo "[ERRO] Python 3 nao encontrado. Instale com:"
    echo "  sudo apt install python3 python3-pip"
    exit 1
fi

PYTHON=$(command -v python3)
echo "  Python: $($PYTHON --version)"

# ── pip ──
if ! command -v pip3 &>/dev/null; then
    echo "  Instalando pip..."
    sudo apt install -y python3-pip
fi

# ── Dependencias do sistema ──
echo "  Verificando dependencias do sistema..."
MISSING=""
for pkg in libegl1 libgl1 libxkbcommon0 libfontconfig1; do
    if ! dpkg -s "$pkg" &>/dev/null 2>&1; then
        MISSING="$MISSING $pkg"
    fi
done
if [ -n "$MISSING" ]; then
    echo "  Instalando dependencias do sistema:$MISSING"
    sudo apt install -y $MISSING
fi

# ── Dependencias Python ──
echo "  Instalando/atualizando dependencias Python..."
$PYTHON -m pip install --upgrade pip --quiet 2>/dev/null || true

BASE_PKGS="PyQt6 markdown rich edge-tts miniaudio pillow mss easyocr langchain-community langchain-chroma chromadb ollama requests keyboard"
if ! $PYTHON -m pip install --break-system-packages $BASE_PKGS; then
    echo "  [AVISO] Tentando sem --break-system-packages..."
    $PYTHON -m pip install $BASE_PKGS || {
        echo "  [ERRO] Falha ao instalar dependencias."
        echo "  Tente criar um ambiente virtual:"
        echo "    python3 -m venv venv"
        echo "    source venv/bin/activate"
        echo "    pip install $BASE_PKGS"
        exit 1
    }
fi

# ── Visao (torch + transformers, opcional) ──
echo ""
echo "  Deseja instalar suporte a VISAO (torch + transformers)? (~1.5 GB, necessario para ler a tela) [s/N]"
read -r VISAO_CHOICE
if [ "$VISAO_CHOICE" = "s" ] || [ "$VISAO_CHOICE" = "S" ]; then
    echo "  Instalando torch e transformers..."
    $PYTHON -m pip install --break-system-packages torch transformers sentencepiece || \
    $PYTHON -m pip install torch transformers sentencepiece
    echo "  Visao instalada."
fi

echo "  Dependencias OK."

# ── Detectar ambiente grafico ──
if [ -z "$DISPLAY" ] && [ -z "$WAYLAND_DISPLAY" ]; then
    echo "  [AVISO] Nenhum servidor grafico detectado (DISPLAY nao definido)."
fi

# ── Hotkey global (opcional) ──
if command -v sudo &>/dev/null; then
    echo ""
    echo "  Deseja ativar a hotkey global (Win+Shift+A)? (Requer sudo) [s/N]"
    read -r HOTKEY_CHOICE
    if [ "$HOTKEY_CHOICE" = "s" ] || [ "$HOTKEY_CHOICE" = "S" ]; then
        echo "  Iniciando com sudo para hotkey global..."
        cd "$SCRIPT_DIR/linux"
        exec sudo -E $PYTHON main.py
    fi
fi

# ── Iniciar ──
echo ""
echo "  Iniciando Aquila IA..."
cd "$SCRIPT_DIR/linux"
exec $PYTHON main.py
