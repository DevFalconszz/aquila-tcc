@echo off
REM ──────────────────────────────────────────────
REM  Aquila IA — Build para Windows
REM  Gera um .exe unico com PyInstaller
REM ──────────────────────────────────────────────

echo === Aquila IA - Build Windows ===
echo.

REM Verificar Python
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERRO] Python nao encontrado!
    echo Baixe de: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python: 
python --version

REM Instalar PyInstaller
echo.
echo Instalando PyInstaller...
python -m pip install --upgrade pip
python -m pip install pyinstaller

REM Instalar dependencias
echo.
echo Instalando dependencias...
python -m pip install PyQt6 markdown rich edge-tts pillow mss easyocr keyboard requests

REM torch e transformers sao grandes — opcionais para visao
echo.
echo Deseja incluir suporte a visao (torch + transformers)? (S/N)
set /p VISAO=
if /i "%VISAO%"=="S" (
    echo Instalando torch e transformers (pode levar varios minutos)...
    python -m pip install torch transformers sentencepiece
)

REM Build
echo.
echo Gerando executavel...
set AQUILA_DIR=%cd%

REM Copiar agentes para o diretorio de build
xcopy /E /I /Y ".opencode" "build_opencode" >nul
xcopy /E /I /Y "windows\*" "build_windows" >nul

python -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name "AquilaIA" ^
    --add-data "build_windows;windows" ^
    --add-data "build_opencode;.opencode" ^
    --add-data "auto_update.py;." ^
    --add-data "annotate.py;." ^
    --hidden-import "keyboard" ^
    --hidden-import "PIL._tkinter_finder" ^
    --collect-all "easyocr" ^
    windows/main.py

REM Limpar
rmdir /S /Q build_opencode 2>nul
rmdir /S /Q build_windows 2>nul

echo.
echo [OK] Executavel gerado em: dist\AquilaIA.exe
echo.
pause
