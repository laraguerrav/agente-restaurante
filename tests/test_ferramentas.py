import sys
from datetime import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from agente.ferramentas import Pedido, carregar_cardapio  # noqa: E402


@pytest.fixture
def pedido():
    return Pedido(carregar_cardapio())


def test_filtra_cardapio_por_categoria(pedido):
    bebidas = pedido.ver_cardapio("bebidas")
    assert {i["id"] for i in bebidas} == {"caju", "cajuina"}


def test_calcula_total_com_taxa_de_entrega(pedido):
    pedido.adicionar_item("baiao", 2)
    pedido.adicionar_item("caju")
    resumo = pedido.resumo()
    assert resumo["subtotal"] == 74.8
    assert resumo["taxa_entrega"] == 6.0
    assert resumo["total"] == 80.8


def test_retirada_nao_cobra_taxa(pedido):
    pedido.adicionar_item("tapioca")
    pedido.definir_entrega(False)
    assert pedido.resumo()["total"] == 14.0


def test_nao_adiciona_item_indisponivel(pedido):
    with pytest.raises(ValueError, match="indisponível"):
        pedido.adicionar_item("peixe")


def test_nao_adiciona_item_inexistente(pedido):
    with pytest.raises(ValueError, match="não existe"):
        pedido.adicionar_item("pizza")


def test_horario_de_funcionamento(pedido):
    assert pedido.esta_aberto(time(12, 0))
    assert not pedido.esta_aberto(time(8, 0))
