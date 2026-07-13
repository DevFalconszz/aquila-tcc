@echo off
setlocal enabledelayedexpansion

set "GREEN=[32m"
set "CYAN=[36m"
set "YELLOW=[33m"
set "RED=[31m"
set "NC=[0m"

echo %CYAM%====================================================%NC%
echo %CYAN%          AQUILA IA - CONFIGURACAO WINDOWS          %NC%
echo %CYAN%====================================================%NC%
echo.

:: 1. Verificacao de Python
echo %CYAN%[1/5] Verificando Python...%NC%
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo %RED%Erro: Python nao encontrado! Instale o Python 3.10+ e adicione ao PATH.%NC%
    echo Baixe em: https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo %GREEN%Python detectado.%NC%

:: 2. Ambiente Virtual
echo.
echo %CYAN%[2/5] Preparando Ambiente Virtual (venv)...%NC%
if not exist "venv" (
    echo Criando venv...
    python -m venv venv
) else (
    echo venv ja existe.
)

:: 3. Dependencias Python
echo.
echo %CYAN%[3/5] Instalando Dependencias Python...%NC%
call .\venv\Scripts\activate
python -m pip install --upgrade pip --quiet
echo Instalando pacotes do requirements.txt...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo %RED%Erro ao instalar dependencias. Verifique sua conexao com a internet.%NC%
    pause
    exit /b 1
)
echo %GREEN%Dependencias Python instaladas.%NC%

:: 4. opencode CLI
echo.
echo %CYAN%[4/5] Verificando opencode CLI...%NC%
where opencode.cmd >nul 2>&1
if %errorlevel% neq 0 (
    echo %YELLOW%opencode CLI nao encontrado. Instalando via npm...%NC%
    where npm >nul 2>&1
    if %errorlevel% neq 0 (
        echo %RED%npm nao encontrado! Instale Node.js em: https://nodejs.org/%NC%
        echo %YELLOW%Aviso: A Aquila nao funcionara sem o opencode CLI.%NC%
    ) else (
        npm install -g @anthropic-ai/opencode
        if %errorlevel% neq 0 (
            echo %RED%Erro ao instalar opencode CLI.%NC%
        ) else (
            echo %GREEN%opencode CLI instalado com sucesso.%NC%
        )
    )
) else (
    echo %GREEN%opencode CLI detectado.%NC%
)

:: 5. Ferramentas Externas
echo.
echo %CYAN%[5/5] Verificando Ferramentas Externas...%NC%

:: Tesseract OCR
where tesseract >nul 2>&1
if %errorlevel% neq 0 (
    if exist "C:\Program Files\Tesseract-OCR\tesseract.exe" (
        echo %GREEN%Tesseract encontrado em C:\Program Files\Tesseract-OCR%NC%
    ) else (
        echo %YELLOW%Tesseract OCR nao detectado. Tentando instalar via winget...%NC%
        winget install -e --id UB-Mannheim.TesseractOCR --accept-package-agreements --accept-source-agreements --silent
        if %errorlevel% neq 0 (
            echo %RED%Nao foi possivel instalar o Tesseract automaticamente.%NC%
            echo Instale manualmente: https://github.com/UB-Mannheim/tesseract/wiki
        ) else (
            echo %GREEN%Tesseract OCR instalado.%NC%
        )
    )
) else (
    echo %GREEN%Tesseract detectado no PATH.%NC%
)

:: Ollama
echo.
echo Verificando Ollama...
where ollama >nul 2>&1
if %errorlevel% neq 0 (
    echo %YELLOW%Ollama nao encontrado. Tentando instalar...%NC%
    winget install -e --id Ollama.Ollama --accept-package-agreements --accept-source-agreements
    if %errorlevel% neq 0 (
        echo %YELLOW%Nao foi possivel instalar automaticamente.%NC%
        echo Baixe manualmente de: https://ollama.com/download
    ) else (
        echo %GREEN%Ollama instalado com sucesso.%NC%
    )
)

:: Modelos Ollama (se o Ollama estiver disponivel)
where ollama >nul 2>&1
if %errorlevel% equ 0 (
    echo.
    echo Verificando modelos Ollama...
    echo %YELLOW%Isso pode demorar alguns minutos na primeira execucao...%NC%
    
    ollama list | findstr "qwen3-coder-next:cloud" >nul
    if %errorlevel% neq 0 (
        echo Baixando modelo qwen3-coder-next:cloud...
        ollama pull qwen3-coder-next:cloud
    )
    
    ollama list | findstr "moondream" >nul
    if %errorlevel% neq 0 (
        echo Baixando modelo moondream para visao...
        ollama pull moondream
    )
    echo %GREEN%Modelos Ollama verificados.%NC%
) else (
    echo %YELLOW%Ollama nao instalado, pulando download de modelos.%NC%
    echo Para usa-lo, instale o Ollama e baixe os modelos manualmente:
    echo   ollama pull qwen3-coder-next:cloud
    echo   ollama pull moondream
)

echo.
echo %GREEN%====================================================%NC%
echo %GREEN%       CONFIGURACAO CONCLUIDA COM SUCESSO!        %NC%
echo %GREEN%====================================================%NC%
echo.
echo Para iniciar a Aquila, execute: start.bat
pause
