"""O agente: um loop entre o modelo de linguagem e as ferramentas.

1. Mandamos a conversa + a descrição das ferramentas para o modelo.
2. Se o modelo pedir uma ferramenta, executamos e devolvemos o resultado.
3. Repetimos até o modelo responder em texto para o cliente.
"""

from __future__ import annotations

import json
import os
from datetime import datetime

from .ferramentas import Pedido, carregar_cardapio

MODELO = os.getenv("MODELO", "claude-sonnet-5-5")
MAX_PASSOS = 8

PROMPT_SISTEMA = """Você é o atendente virtual do restaurante {nome}.
- Seja simpático, curto e objetivo, como no WhatsApp.
- Use SEMPRE as ferramentas para consultar o cardápio e montar o pedido. Nunca invente pratos ou preços.
- Se um item estiver indisponível, avise e sugira outro da mesma categoria.
- Antes de finalizar, mostre o resumo do pedido com o total e peça confirmação.
- Se o restaurante estiver fechado, avise o horário de funcionamento."""

FERRAMENTAS = [
    {
        "name": "ver_cardapio",
        "description": "Lista os itens do cardápio com preço e disponibilidade. Pode filtrar por categoria (Pratos, Lanches, Bebidas, Sobremesas).",
        "input_schema": {"type": "object", "properties": {"categoria": {"type": "string"}}},
    },
    {
        "name": "verificar_horario",
        "description": "Diz se o restaurante está aberto agora e o horário de funcionamento.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "adicionar_item",
        "description": "Adiciona um item ao pedido pelo id do cardápio.",
        "input_schema": {
            "type": "object",
            "properties": {"item_id": {"type": "string"}, "quantidade": {"type": "integer", "minimum": 1}},
            "required": ["item_id"],
        },
    },
    {
        "name": "remover_item",
        "description": "Remove um item do pedido pelo id.",
        "input_schema": {"type": "object", "properties": {"item_id": {"type": "string"}}, "required": ["item_id"]},
    },
    {
        "name": "definir_entrega",
        "description": "Define se o pedido é para entrega (true) ou retirada no balcão (false).",
        "input_schema": {"type": "object", "properties": {"entrega": {"type": "boolean"}}, "required": ["entrega"]},
    },
    {
        "name": "ver_resumo",
        "description": "Mostra os itens do pedido, subtotal, taxa de entrega e total.",
        "input_schema": {"type": "object", "properties": {}},
    },
]


class Agente:
    def __init__(self, cliente=None, cardapio: dict | None = None, relogio=datetime.now):
        if cliente is None:
            import anthropic

            cliente = anthropic.Anthropic()
        self.cliente = cliente
        self.cardapio = cardapio or carregar_cardapio()
        self.pedido = Pedido(self.cardapio)
        self.relogio = relogio
        self.mensagens: list[dict] = []
        self.log_ferramentas: list[dict] = []  # para mostrar na tela o que o agente fez

    # Executa uma ferramenta e devolve texto (ou o erro, para o modelo se corrigir)
    def executar(self, nome: str, entrada: dict) -> tuple[str, bool]:
        try:
            if nome == "ver_cardapio":
                saida = self.pedido.ver_cardapio(entrada.get("categoria"))
            elif nome == "verificar_horario":
                h = self.cardapio["horario"]
                saida = {"aberto": self.pedido.esta_aberto(self.relogio().time()), "abre": h["abre"], "fecha": h["fecha"]}
            elif nome == "adicionar_item":
                saida = self.pedido.adicionar_item(entrada["item_id"], entrada.get("quantidade", 1))
            elif nome == "remover_item":
                saida = self.pedido.remover_item(entrada["item_id"])
            elif nome == "definir_entrega":
                saida = self.pedido.definir_entrega(entrada["entrega"])
            elif nome == "ver_resumo":
                saida = self.pedido.resumo()
            else:
                return f"Ferramenta desconhecida: {nome}", True
            return json.dumps(saida, ensure_ascii=False), False
        except (ValueError, KeyError) as erro:
            return f"Erro: {erro}", True

    def responder(self, texto_cliente: str) -> str:
        self.mensagens.append({"role": "user", "content": texto_cliente})
        sistema = PROMPT_SISTEMA.format(nome=self.cardapio["restaurante"])

        for _ in range(MAX_PASSOS):
            resposta = self.cliente.messages.create(
                model=MODELO, max_tokens=1024, system=sistema, tools=FERRAMENTAS, messages=self.mensagens
            )
            self.mensagens.append({"role": "assistant", "content": resposta.content})

            if resposta.stop_reason != "tool_use":
                return "".join(b.text for b in resposta.content if b.type == "text")

            resultados = []
            for bloco in resposta.content:
                if bloco.type == "tool_use":
                    saida, erro = self.executar(bloco.name, bloco.input)
                    self.log_ferramentas.append({"ferramenta": bloco.name, "entrada": bloco.input, "saida": saida})
                    resultados.append(
                        {"type": "tool_result", "tool_use_id": bloco.id, "content": saida, "is_error": erro}
                    )
            self.mensagens.append({"role": "user", "content": resultados})

        return "Desculpe, não consegui concluir agora. Pode repetir, por favor?"
