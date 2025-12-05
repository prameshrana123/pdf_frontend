import streamlit as st
import requests
import aiohttp
import asyncio
import os

# ------------------- Backend URL -------------------
FASTAPI_URL = "https://pdf-project-c5v3.onrender.com"

# ------------------- Page config -------------------
st.set_page_config(
    page_title="RAG PDF Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
        body { background-color: #111; }
        .stTextInput textarea { font-size: 1.1rem !important; }
        .assistant-bubble {
            background-color: #1e1e1e;
            padding: 14px;
            border-radius: 10px;
            margin-bottom: 10px;
            color: white;
        }
        .user-bubble {
            background-color: #004b8d;
            padding: 14px;
            border-radius: 10px;
            margin-bottom: 10px;
            color: white;
        }
    </style>
""", unsafe_allow_html=True)

st.title("📄 RAG PDF Assistant")


# --------------------------- SIDEBAR PDF UPLOAD ---------------------------
st.sidebar.header("📁 PDF Manager")

uploaded_pdf = st.sidebar.file_uploader("Upload a PDF", type=["pdf"])

if uploaded_pdf and st.sidebar.button("Ingest PDF"):
    with st.spinner("Processing PDF..."):
        files = {"file": (uploaded_pdf.name, uploaded_pdf.read(), "application/pdf")}
        resp = requests.post(f"{FASTAPI_URL}/ingest_pdf", files=files)
    st.sidebar.success("PDF Ingested Successfully!")
    st.sidebar.write(resp.json())


# --------------------------- Chat History ---------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Render chat bubbles
for role, message in st.session_state.chat_history:
    bubble = "user-bubble" if role == "user" else "assistant-bubble"
    st.markdown(f"<div class='{bubble}'>{message}</div>", unsafe_allow_html=True)


# --------------------------- Query Box ---------------------------
query = st.text_input("Ask a question from the PDF:")

async def ask_fastapi(q):
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{FASTAPI_URL}/ask",
            json={"question": q}   # <-- FIXED: send JSON body, not params
        ) as res:
            return await res.json()

# --------------------------- Send Button ---------------------------
if st.button("Send") and query.strip():
    st.session_state.chat_history.append(("user", query))

    with st.spinner("Thinking..."):
        result = asyncio.run(ask_fastapi(query))

    answer = result.get("answer", "No answer returned.")
    st.session_state.chat_history.append(("assistant", answer))

    st.rerun()
