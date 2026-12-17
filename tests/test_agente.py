"""Testa o loop do agente com um modelo falso (sem chamar a API)."""

import sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from agente.agente import Agente  # noqa: E402


class ModeloFalso:
    """Responde com uma sequência pré-definida, como se fosse o Claude."""

    def __init__(self, respostas):
        self.respostas = list(respostas)
        self.messages = self

    def create(self, **_):
        return self.respostas.pop(0)


def usa_ferramenta(nome, entrada, id_="t1"):
    return NS(stop_reason="tool_use", content=[NS(type="tool_use", name=nome, input=entrada, id=id_)])


def texto(t):
    return NS(stop_reason="end_turn", content=[NS(type="text", text=t)])


def test_agente_usa_ferramenta_e_responde():
    modelo = ModeloFalso([usa_ferramenta("adicionar_item", {"item_id": "baiao"}), texto("Adicionei!")])
    agente = Agente(cliente=modelo)
    assert agente.responder("quero um baião") == "Adicionei!"
    assert agente.pedido.itens == {"baiao": 1}


def test_erro_da_ferramenta_volta_para_o_modelo():
    modelo = ModeloFalso([usa_ferramenta("adicionar_item", {"item_id": "peixe"}), texto("Está indisponível.")])
    agente = Agente(cliente=modelo)
    agente.responder("quero o peixe")
    resultado = agente.mensagens[2]["content"][0]
    assert resultado["is_error"] is True
    assert "indisponível" in resultado["content"]
