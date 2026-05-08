
import sys
import os

# Adiciona o diretório linux ao path para importar o brain
sys.path.append(os.path.abspath("linux"))

from brain import AquilaBrain

def test_brain():
    print("Iniciando teste de comunicação com o modelo qwen3-coder-next...")
    try:
        brain = AquilaBrain(model="qwen3-coder-next:cloud")
        response = brain.ask("Olá, quem é você e qual modelo você está usando?")
        print(f"\nResposta da Áquila:\n{response}")
        print("\nTeste concluído com sucesso!")
    except Exception as e:
        print(f"\nErro durante o teste: {e}")

if __name__ == "__main__":
    test_brain()
