@echo off
REM ──────────────────────────────────────────────
REM  Aquila IA — Inicializador Windows
REM  Baixa dependencias e inicia o assistente
REM ──────────────────────────────────────────────

cd /d "%~dp0"

echo === Aquila IA ===
echo.

REM Verificar Python
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERRO] Python nao encontrado!
    echo Baixe de: https://www.python.org/downloads/
    echo Na instalacao, marque "Add Python to PATH"
    pause
    exit /b 1
)

echo [OK] Python:
python --version

REM Instalar dependencias
echo.
echo Instalando dependencias (primeira execucao pode demorar)...
python -m pip install --upgrade pip --quiet

python -m pip install ^
    PyQt6 ^
    markdown ^
    rich ^
    edge-tts ^
    pillow ^
    mss ^
    easyocr ^
    keyboard ^
    requests

REM torch e transformers sao grandes — instalacao sob demanda
echo.
echo Deseja instalar suporte a VISAO (torch + transformers)? (~1.5 GB) (S/N)
set /p VISAO=
if /i "%VISAO%"=="S" (
    echo Instalando torch e transformers...
    python -m pip install torch transformers sentencepiece
)

REM Iniciar
echo.
echo Iniciando Aquila IA...
cd windows
python main.py

pause
