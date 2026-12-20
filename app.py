"""Gemini Studio — run with:  streamlit run app.py"""

from __future__ import annotations

import streamlit as st
from dotenv import load_dotenv
from PIL import Image

from gemini_studio import core

load_dotenv()
st.set_page_config(page_title="Gemini Studio", page_icon="✨", layout="centered")

# ── Sidebar: key, model, mode ────────────────────────────────────────────────
with st.sidebar:
    st.title("✨ Gemini Studio")
    st.caption("Question answering, chat and image understanding.")
    mode = st.radio("Mode", ["💬 Chat", "❓ Quick answer", "🖼️ Vision"], label_visibility="collapsed")
    st.divider()
    model = st.selectbox("Model", [core.DEFAULT_MODEL, "gemini-2.5-pro", "gemini-2.5-flash-lite"], index=0)
    typed_key = "" if core.api_key() else st.text_input("Gemini API key", type="password", help="Used only for this session; never stored. Free keys: aistudio.google.com/apikey")
    temperature = st.slider("Creativity", 0.0, 1.0, 0.6, 0.1)


@st.cache_resource(show_spinner=False)
def client_for(key: str):
    return core.make_client(key or None)


try:
    client = client_for(typed_key)
except ValueError as error:
    st.info(f"🔑 {error}")
    st.stop()

# ── Chat ─────────────────────────────────────────────────────────────────────
if mode == "💬 Chat":
    st.header("💬 Chat")
    session: core.ChatSession = st.session_state.setdefault("chat", core.ChatSession())
    if st.sidebar.button("New conversation", use_container_width=True):
        session.clear()
    for role, text in session.messages():
        st.chat_message(role).markdown(text)
    if prompt := st.chat_input("Ask anything…"):
        st.chat_message("user").markdown(prompt)
        with st.chat_message("assistant"):
            try:
                st.write_stream(session.stream_reply(client, prompt, model=model, temperature=temperature))
            except Exception as error:  # noqa: BLE001 - shown to the user
                session.turns.pop()
                st.error(f"Gemini could not answer: {error}")

# ── Quick answer ─────────────────────────────────────────────────────────────
elif mode == "❓ Quick answer":
    st.header("❓ Quick answer")
    question = st.text_area("Your question", placeholder="e.g. Explain transformers in three sentences.")
    if st.button("Ask", type="primary", disabled=not question.strip()):
        with st.spinner("Thinking…"):
            try:
                st.markdown(core.ask(client, question, model=model, temperature=temperature))
            except Exception as error:  # noqa: BLE001
                st.error(f"Gemini could not answer: {error}")

# ── Vision ───────────────────────────────────────────────────────────────────
else:
    st.header("🖼️ Vision")
    upload = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png", "webp"])
    prompt = st.text_input("What would you like to know? (optional)", placeholder="e.g. What is written on the sign?")
    if upload:
        image = Image.open(upload)
        st.image(image, use_container_width=True)
        if st.button("Analyse image", type="primary"):
            with st.spinner("Looking at the image…"):
                try:
                    st.markdown(core.describe_image(client, image, prompt, model=model))
                except Exception as error:  # noqa: BLE001
                    st.error(f"Gemini could not analyse the image: {error}")
