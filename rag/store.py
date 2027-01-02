# app.py: Streamlit interface for the Document Assistant
import os
import tempfile
import streamlit as st
from rag.loader import load_pdf
from rag.qa import answer

st.set_page_config(page_title="RAG Document Assistant", page_icon="📄")
st.title("📄 RAG Document Assistant")
st.caption("Upload a PDF, then ask questions or request a summary or exam notes.")

uploaded = st.file_uploader("Upload a PDF", type="pdf")

# read the PDF once per new upload
file_key = (uploaded.name, uploaded.size) if uploaded else None
if uploaded and st.session_state.get("file_key") != file_key:
    with st.spinner("Reading your PDF..."):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "upload.pdf")
            with open(path, "wb") as f:
                f.write(uploaded.getbuffer())
            pages = load_pdf(path)

    if not pages:
        st.error("No text found. This may be a scanned PDF (images only).")
        st.stop()

    st.session_state.pages = pages
    st.session_state.file_key = file_key
    st.session_state.messages = []
    st.success(f"Read {len(pages)} pages.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# lets you check what was actually extracted from the PDF
if "pages" in st.session_state:
    with st.expander("Extracted text"):
        st.text("\n\n".join(p["text"] for p in st.session_state.pages))

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

question = st.chat_input("Ask about your PDF", disabled="pages" not in st.session_state)

if question:
    history = list(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = answer(question, st.session_state.pages, history)
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})# app.py: Streamlit interface for the Document Assistant
