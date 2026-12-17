"""Ferramentas que o agente pode usar.

São funções Python comuns, sem IA: consultam o cardápio e montam o pedido.
Ficam separadas do agente para poderem ser testadas sozinhas.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import time
from pathlib import Path

CARDAPIO_PADRAO = Path(__file__).resolve().parents[2] / "data" / "cardapio.json"


def carregar_cardapio(caminho: Path = CARDAPIO_PADRAO) -> dict:
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


@dataclass
class Pedido:
    """Pedido em andamento de um cliente."""

    cardapio: dict
    itens: dict[str, int] = field(default_factory=dict)  # id do item -> quantidade
    entrega: bool = True

    # ---------- consultas ----------
    def ver_cardapio(self, categoria: str | None = None) -> list[dict]:
        itens = self.cardapio["itens"]
        if categoria:
            itens = [i for i in itens if i["categoria"].lower() == categoria.lower()]
        return [
            {k: i[k] for k in ("id", "nome", "categoria", "preco", "descricao", "disponivel")}
            for i in itens
        ]

    def esta_aberto(self, agora: time) -> bool:
        abre = time.fromisoformat(self.cardapio["horario"]["abre"])
        fecha = time.fromisoformat(self.cardapio["horario"]["fecha"])
        return abre <= agora <= fecha

    # ---------- alterações ----------
    def _buscar(self, item_id: str) -> dict:
        for item in self.cardapio["itens"]:
            if item["id"] == item_id:
                return item
        raise ValueError(f"Item '{item_id}' não existe no cardápio.")

    def adicionar_item(self, item_id: str, quantidade: int = 1) -> str:
        if quantidade < 1:
            raise ValueError("A quantidade precisa ser pelo menos 1.")
        item = self._buscar(item_id)
        if not item["disponivel"]:
            raise ValueError(f"'{item['nome']}' está indisponível hoje.")
        self.itens[item_id] = self.itens.get(item_id, 0) + quantidade
        return f"{quantidade}x {item['nome']} adicionado."

    def remover_item(self, item_id: str) -> str:
        item = self._buscar(item_id)
        if item_id not in self.itens:
            raise ValueError(f"'{item['nome']}' não está no pedido.")
        del self.itens[item_id]
        return f"{item['nome']} removido."

    def definir_entrega(self, entrega: bool) -> str:
        self.entrega = entrega
        return "Entrega em casa." if entrega else "Retirada no balcão."

    # ---------- resumo ----------
    def resumo(self) -> dict:
        linhas = []
        subtotal = 0.0
        for item_id, qtd in self.itens.items():
            item = self._buscar(item_id)
            valor = round(item["preco"] * qtd, 2)
            subtotal += valor
            linhas.append({"item": item["nome"], "quantidade": qtd, "valor": valor})
        taxa = self.cardapio["taxa_entrega"] if (self.entrega and linhas) else 0.0
        return {
            "itens": linhas,
            "subtotal": round(subtotal, 2),
            "taxa_entrega": taxa,
            "total": round(subtotal + taxa, 2),
            "tipo": "entrega" if self.entrega else "retirada",
        }
