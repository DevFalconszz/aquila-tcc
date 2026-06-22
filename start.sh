#!/usr/bin/env bash
set -e

# ──────────────────────────────────────────────
#  Áquila IA — Inicializador Linux
#  Baixa dependências e inicia o assistente
# ──────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Áquila IA ==="
echo "Preparando ambiente Linux..."

# ── Verificar Python ──
if ! command -v python3 &>/dev/null; then
    echo "[ERRO] Python 3 nao encontrado. Instale com:"
    echo "  sudo apt install python3 python3-pip"
    exit 1
fi

PYTHON=$(command -v python3)
echo "[OK] Python: $($PYTHON --version)"

# ── pip ──
if ! command -v pip3 &>/dev/null; then
    echo "Instalando pip..."
    sudo apt install -y python3-pip
fi

# ── Dependências do sistema (para PyQt6 + miniaudio) ──
echo "[...] Verificando dependencias do sistema..."
MISSING=""
for pkg in libegl1 libgl1 libxkbcommon0 libfontconfig1; do
    if ! dpkg -s "$pkg" &>/dev/null 2>&1; then
        MISSING="$MISSING $pkg"
    fi
done
if [ -n "$MISSING" ]; then
    echo "Instalando:$MISSING"
    sudo apt install -y $MISSING
fi

# ── Dependências Python ──
echo "[...] Instalando/atualizando dependencias Python..."
$PYTHON -m pip install --upgrade pip --quiet

BASE_PKGS="PyQt6 markdown rich edge-tts miniaudio pillow mss easyocr langchain-community langchain-chroma chromadb ollama requests keyboard"
$PYTHON -m pip install --break-system-packages $BASE_PKGS 2>/dev/null \
    || $PYTHON -m pip install $BASE_PKGS

# ── Visão (torch + transformers, opcional) ──
echo ""
echo "Deseja instalar suporte a VISAO (torch + transformers)? (~1.5 GB, necessario para ler a tela) [s/N]"
read -r VISAO_CHOICE
if [ "$VISAO_CHOICE" = "s" ] || [ "$VISAO_CHOICE" = "S" ]; then
    echo "Instalando torch e transformers..."
    $PYTHON -m pip install --break-system-packages torch transformers sentencepiece 2>/dev/null \
        || $PYTHON -m pip install torch transformers sentencepiece
    echo "[OK] Visao instalada."
fi

echo "[OK] Dependencias instaladas."

# ── Detectar ambiente gráfico ──
if [ -z "$DISPLAY" ] && [ -z "$WAYLAND_DISPLAY" ]; then
    echo "[AVISO] Nenhum servidor grafico detectado (DISPLAY nao definido)."
    echo "Tentando iniciar mesmo assim..."
fi

# ── Hotkey global (opcional) ──
if command -v sudo &>/dev/null; then
    echo ""
    echo "Deseja ativar a hotkey global (Win+Shift+A)? (Requer sudo) [s/N]"
    read -r HOTKEY_CHOICE
    if [ "$HOTKEY_CHOICE" = "s" ] || [ "$HOTKEY_CHOICE" = "S" ]; then
        echo "Instalando dependencia para hotkey global..."
        $PYTHON -m pip install --break-system-packages keyboard 2>/dev/null || true
        echo "Iniciando com sudo para hotkey global..."
        cd "$SCRIPT_DIR/linux"
        exec sudo $PYTHON main.py 2>/dev/null
    fi
fi

# ── Iniciar (modo normal) ──
echo ""
echo "Iniciando Áquila IA..."
cd "$SCRIPT_DIR/linux"
exec $PYTHON main.py 2>/dev/null
