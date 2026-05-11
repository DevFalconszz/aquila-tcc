@echo off
setlocal enabledelayedexpansion

:: Cores (Simulado)
set "GREEN=[32m"
set "CYAN=[36m"
set "YELLOW=[33m"
set "RED=[31m"
set "NC=[0m"

echo %CYAN%====================================================%NC%
echo %CYAN%          AQUILA IA - CONFIGURACAO WINDOWS          %NC%
echo %CYAN%====================================================%NC%

:: 1. Verificacao de Python
echo.
echo %CYAN%[1/4] Verificando Python...%NC%
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo %RED%Erro: Python nao encontrado! Instale o Python 3.10+ e adicione ao PATH.%NC%
    exit /b 1
)
echo %GREEN%Python detectado.%NC%

:: 2. Ambiente Virtual
echo.
echo %CYAN%[2/4] Preparando Ambiente Virtual (venv)...%NC%
if not exist "venv" (
    echo Criando venv...
    python -m venv venv
) else (
    echo venv ja existe.
)

:: 3. Dependencias
echo.
echo %CYAN%[3/4] Instalando Dependencias...%NC%
call .\venv\Scripts\activate
python -m pip install --upgrade pip
echo Instalando pacotes do requirements.txt...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo %RED%Erro ao instalar dependencias. Verifique sua conexao com a internet.%NC%
    pause
    exit /b 1
)
echo %GREEN%Dependencias instaladas.%NC%

:: 4. Verificacao de Ferramentas Externas
echo.
echo %CYAN%[4/4] Verificando Ferramentas Externas...%NC%

:: Tesseract
where tesseract >nul 2>&1
if %errorlevel% neq 0 (
    if exist "C:\Program Files\Tesseract-OCR\tesseract.exe" (
        echo %GREEN%Tesseract encontrado em C:\Program Files\Tesseract-OCR%NC%
    ) else (
        echo %YELLOW%Aviso: Tesseract OCR nao detectado no PATH.%NC%
        echo Tentando instalar via winget...
        winget install -e --id UB-Mannheim.TesseractOCR --accept-package-agreements --accept-source-agreements --silent
        if %errorlevel% neq 0 (
            echo %RED%Nao foi possivel instalar o Tesseract automaticamente.%NC%
            echo Por favor, instale manualmente: https://github.com/UB-Mannheim/tesseract/wiki
        )
    )
) else (
    echo %GREEN%Tesseract detectado no PATH.%NC%
)

:: Ollama Models
echo Verificando modelos Ollama...
ollama list | findstr "qwen3-coder-next:cloud" >nul
if %errorlevel% neq 0 (
    echo %YELLOW%Baixando modelo qwen3-coder-next:cloud...%NC%
    ollama pull qwen3-coder-next:cloud
)

ollama list | findstr "moondream" >nul
if %errorlevel% neq 0 (
    echo %YELLOW%Baixando modelo moondream para visao...%NC%
    ollama pull moondream
)

echo.
echo %GREEN%====================================================%NC%
echo %GREEN%       CONFIGURACAO CONCLUIDA COM SUCESSO!        %NC%
echo %GREEN%====================================================%NC%
echo.
echo Para iniciar a Aquila, execute: start.bat
pause
