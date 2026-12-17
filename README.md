# 🍽️ Agente de IA para atendimento de restaurante

Um atendente virtual que conversa com o cliente, **consulta o cardápio, monta o pedido e calcula o total**, usando um modelo de linguagem (Claude) com **ferramentas** (*tool use*).

O ponto principal do projeto: a IA **não inventa pratos nem preços**. Ela só conversa. Quem consulta o cardápio, valida o que está disponível e faz as contas é o código Python, chamado pelo agente quando ele precisa.

## Como funciona

```mermaid
flowchart LR
    C[Cliente] -->|mensagem| A[Agente / Claude]
    A -->|pede uma ferramenta| F[Ferramentas em Python]
    F -->|resultado ou erro| A
    F --- D[(cardapio.json)]
    A -->|resposta final| C
```

1. A mensagem do cliente vai para o modelo junto com a **descrição das ferramentas** disponíveis.
2. Se o modelo precisa de uma informação (por exemplo, o cardápio de bebidas), ele **pede uma ferramenta**.
3. O código executa a ferramenta e devolve o resultado. Se der erro (item indisponível, por exemplo), o erro volta para o modelo, que se corrige e avisa o cliente.
4. O ciclo se repete até o modelo responder em texto.

| Ferramenta | O que faz |
| --- | --- |
| `ver_cardapio` | Lista itens, preços e disponibilidade (com filtro por categoria) |
| `verificar_horario` | Diz se o restaurante está aberto |
| `adicionar_item` / `remover_item` | Monta o pedido, recusando itens indisponíveis |
| `definir_entrega` | Entrega ou retirada (muda a taxa) |
| `ver_resumo` | Subtotal, taxa de entrega e total |

## Decisões de projeto

- **Regras de negócio fora da IA:** preço, disponibilidade e total são calculados em Python (`ferramentas.py`). Assim o resultado é sempre correto e testável.
- **Erros voltam para o modelo:** em vez de quebrar, a ferramenta devolve `is_error`, e o agente explica ao cliente e sugere outra opção.
- **Limite de passos:** o loop para depois de 8 chamadas, para não ficar preso.
- **Testes sem gastar API:** os testes usam um "modelo falso" que simula as respostas do Claude.

## Como rodar

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sua_chave"

streamlit run app.py               # interface web
PYTHONPATH=src python -m agente.cli  # ou pelo terminal
pytest                             # testes
```

Para usar outro restaurante, basta trocar o `data/cardapio.json`.

## Estrutura

```
├── app.py                  # interface web (Streamlit)
├── data/cardapio.json      # cardápio de exemplo
├── src/agente/
│   ├── agente.py           # loop do agente + descrição das ferramentas
│   ├── ferramentas.py      # regras do pedido (sem IA)
│   └── cli.py              # conversa pelo terminal
└── tests/                  # testes das ferramentas e do loop
```

## Próximos passos

- Salvar o pedido em banco de dados e enviar para a impressora da cozinha
- Conectar ao WhatsApp
- Adicionais e observações por item ("sem cebola")

---
Feito por **Lara Guerra** · [Portfólio](https://laraguerrav.github.io) · [LinkedIn](https://linkedin.com/in/laraguerra)
