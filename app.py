# app.py: Streamlit interface for the RAG Document Assistant
import os
import tempfile
import streamlit as st
from rag.loader import load_pdf
from rag.chunker import chunk_pages
from rag.store import index_chunks, reset
from rag.qa import answer

st.set_page_config(page_title="RAG Document Assistant", page_icon="📄")
st.title("📄 RAG Document Assistant")
st.caption("Upload a PDF and ask questions. Answers come only from the document.")

uploaded = st.file_uploader("Upload a PDF", type="pdf")

# index the PDF once per new upload
if uploaded and st.session_state.get("loaded_name") != uploaded.name:
    with st.spinner("Reading and indexing your PDF..."):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, uploaded.name)
            with open(path, "wb") as f:
                f.write(uploaded.getbuffer())
            pages = load_pdf(path)

        if not pages:
            st.error("No text found. This may be a scanned PDF (images only).")
            st.stop()

        reset()
        n = index_chunks(chunk_pages(pages))
        st.session_state.loaded_name = uploaded.name
        st.session_state.messages = []
        st.success(f"Indexed {len(pages)} pages into {n} chunks.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# show chat history
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])
        if m.get("sources"):
            with st.expander("Sources"):
                for src, page in m["sources"]:
                    st.write(f"{src}, page {page}")

# new question
ready = "loaded_name" in st.session_state
if question := st.chat_input("Ask about your PDF", disabled=not ready):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = answer(question)
        st.write(result["answer"])
        if result["sources"]:
            with st.expander("Sources"):
                for src, page in result["sources"]:
                    st.write(f"{src}, page {page}")

    st.session_state.messages.append(
        {"role": "assistant", "content": result["answer"], "sources": result["sources"]}
    )

    # new question
ready = "loaded_name" in st.session_state
if question := st.chat_input("Ask about your PDF", disabled=not ready):
    history = list(st.session_state.messages)        # NEW: chat so far, before this question
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = answer(question, history=history)   # CHANGED: pass the history
        st.write(result["answer"])
        if result["sources"]:
            with st.expander("Sources"):
                for src, page in result["sources"]:
                    st.write(f"{src}, page {page}")

    st.session_state.messages.append(
        {"role": "assistant", "content": result["answer"], "sources": result["sources"]}
    )