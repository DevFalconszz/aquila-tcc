@echo off
REM Aquila IA — Inicializador Rapido

cd /d "%~dp0\windows"

if not exist "venv" (
    echo [ERRO] Execute setup.bat primeiro para configurar o ambiente.
    pause
    exit /b 1
)

call .\venv\Scripts\activate
python main.py
pause
