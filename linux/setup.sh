# --- Áquila IA: Automated Setup Script (Linux) ---
# Este script automatiza a instalação com uma interface limpa.

set -e

# Cores
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

LOG_FILE="setup.log"
rm -f $LOG_FILE

echo -e "${CYAN}====================================================${NC}"
echo -e "${CYAN}          ÁQUILA IA - INSTALAÇÃO AUTOMATIZADA       ${NC}"
echo -e "${CYAN}====================================================${NC}"

# Função para rodar comandos silenciosamente com um indicador
run_task() {
    local task_name=$1
    local command=$2
    echo -ne "${YELLOW}➜ $task_name... ${NC}"
    
    if eval "$command" >> $LOG_FILE 2>&1; then
        echo -e "${GREEN}CONCLUÍDO ✔${NC}"
    else
        echo -e "${RED}FALHOU ✖${NC}"
        echo -e "${RED}Verifique o arquivo $LOG_FILE para mais detalhes.${NC}"
        exit 1
    fi
}

# 1. Sistema
echo -e "\n${CYAN}[1/4] Configurando Dependências do Sistema${NC}"
echo -e "${YELLOW}Nota: Pode ser necessária a senha do sudo.${NC}"
run_task "Atualizando repositórios" "sudo apt update"
run_task "Instalando pacotes base" "sudo apt install -y python3-pip python3-venv python3-dev build-essential python3-evdev libportaudio2 portaudio19-dev libsndfile1 tesseract-ocr tesseract-ocr-por libasound2-dev ffmpeg libespeak-ng-dev"

# 2. Ambiente Virtual
echo -e "\n${CYAN}[2/4] Preparando Ambiente Python${NC}"
if [ ! -d "venv" ]; then
    run_task "Criando venv" "python3 -m venv venv"
else
    echo -e "${GREEN}➜ venv já existe. ✔${NC}"
fi

# 3. Dependências Python
echo -e "\n${CYAN}[3/4] Instalando Requisitos do Projeto${NC}"
run_task "Atualizando pip" "venv/bin/pip install --upgrade pip"
run_task "Instalando bibliotecas (isso pode demorar)" "venv/bin/pip install -r requirements.txt"

# 4. Finalização
echo -e "\n${CYAN}[4/4] Verificação Final${NC}"
if [ -f "main.py" ]; then
    echo -e "${GREEN}✔ Sistema Áquila pronto para uso!${NC}"
    echo -e "\n${YELLOW}Para iniciar:${NC}"
    echo -e "   1. source venv/bin/activate"
    echo -e "   2. python main.py"
else
    echo -e "${RED}✖ Erro: Arquivo main.py não encontrado.${NC}"
fi

echo -e "\n${CYAN}Dica: Se houver erros, consulte o arquivo: $LOG_FILE${NC}"
echo -e "${CYAN}====================================================${NC}"
