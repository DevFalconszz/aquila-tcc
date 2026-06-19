import sys
import os

sys.path.append(os.path.abspath("linux"))

from brain import AquilaBrain

def test_brain():
    print("Iniciando teste de comunicacao com a Aquila via OpenCode...")
    try:
        brain = AquilaBrain()
        response = brain.ask("Ola, quem e voce e qual modelo voce esta usando?")
        print(f"\nResposta da Aquila:\n{response}")
        print("\nTeste concluido com sucesso!")
    except Exception as e:
        print(f"\nErro durante o teste: {e}")

if __name__ == "__main__":
    test_brain()
