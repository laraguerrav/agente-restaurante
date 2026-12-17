"""Interface web: streamlit run app.py"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))
from agente.agente import Agente  # noqa: E402

st.set_page_config(page_title="Atendente IA – Restaurante", page_icon="🍽️")

if "agente" not in st.session_state:
    st.session_state.agente = Agente()
    st.session_state.chat = []

agente: Agente = st.session_state.agente
st.title(f"🍽️ {agente.cardapio['restaurante']}")
st.caption("Atendente virtual com IA: consulta o cardápio e monta seu pedido.")

for papel, texto in st.session_state.chat:
    st.chat_message(papel).write(texto)

if pergunta := st.chat_input("Ex.: quero um baião de dois e um suco"):
    st.chat_message("user").write(pergunta)
    with st.spinner("Pensando..."):
        resposta = agente.responder(pergunta)
    st.chat_message("assistant").write(resposta)
    st.session_state.chat += [("user", pergunta), ("assistant", resposta)]

with st.sidebar:
    st.subheader("🧾 Pedido atual")
    resumo = agente.pedido.resumo()
    for linha in resumo["itens"]:
        st.write(f"{linha['quantidade']}x {linha['item']} — R$ {linha['valor']:.2f}")
    st.write(f"Taxa de entrega: R$ {resumo['taxa_entrega']:.2f}")
    st.metric("Total", f"R$ {resumo['total']:.2f}")
    with st.expander("🔧 Ferramentas usadas pelo agente"):
        st.json(agente.log_ferramentas)
