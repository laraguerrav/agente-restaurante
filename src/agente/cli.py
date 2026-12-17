"""Conversa com o agente pelo terminal: python -m agente.cli"""

from .agente import Agente


def main() -> None:
    agente = Agente()
    print(f"Atendente do {agente.cardapio['restaurante']} (digite 'sair' para encerrar)\n")
    while True:
        texto = input("Você: ").strip()
        if texto.lower() in {"sair", "exit"}:
            break
        print(f"Atendente: {agente.responder(texto)}\n")


if __name__ == "__main__":
    main()
