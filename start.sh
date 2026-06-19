#!/bin/bash
# Iniciar a Áquila IA
cd "$(dirname "$0")/linux"

if [ -d "venv" ]; then
    source venv/bin/activate
fi

python3 main.py
