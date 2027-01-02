import html
import os
import tempfile
import streamlit as st
from rag.loader import load_pdf
from rag.qa import answer

st.set_page_config(page_title="Document AI", page_icon="✦", layout="wide")
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root {color-scheme:dark;}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {background:#000!important;color:#f5f5f5;}
.stApp, .stApp button, .stApp textarea, .stApp input, .stApp h1, .stApp h2, .stApp h3 {font-family:Inter,sans-serif;}
[data-testid="stSidebar"] {background:#0a0a0c!important;border-right:1px solid #242831;}
[data-testid="stSidebar"] .block-container {padding-top:2rem;}
[data-testid="stMainBlockContainer"] {max-width:960px;padding-top:2rem;}
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {background:#000!important;}
[data-testid="stFileUploaderDropzone"] {background:#0d1118;border:1px dashed #365578;border-radius:14px;padding:1rem;transition:all .2s ease;}
[data-testid="stFileUploaderDropzone"]:hover {border-color:#60a5fa;box-shadow:0 0 14px #60a5fa18;}
.stButton button, [data-testid="stFileUploaderDropzone"] button {background:#111318;color:#e5e7eb;border:1px solid #29313e;border-radius:10px;transition:all .2s ease;min-height:42px;}
.stButton button:hover, [data-testid="stFileUploaderDropzone"] button:hover {border-color:#60a5fa;color:#bfdbfe;background:#111b29;box-shadow:0 0 12px #60a5fa20;}
[data-testid="stChatMessage"] {background:#090b0e;border:1px solid #1d222b;border-radius:16px;padding:1.15rem;margin-bottom:12px;}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {background:#111925;border-color:#26384d;}
[data-testid="stChatInput"] {background:#111318;border:1px solid #334d70;border-radius:16px;box-shadow:0 0 16px #60a5fa12;}
[data-testid="stChatInput"]:focus-within {border-color:#60a5fa;box-shadow:0 0 18px #60a5fa25;}
[data-testid="stChatInput"] textarea {color:#f5f5f5;}
[data-testid="stExpander"] {background:#0d1015;border:1px solid #252e3b;border-radius:10px;}
.brand {display:flex;align-items:center;gap:12px;margin-bottom:24px;}
.logo {display:grid;place-items:center;width:42px;height:42px;border-radius:13px;background:#11233b;border:1px solid #34577e;color:#93c5fd;font-size:25px;box-shadow:0 0 16px #60a5fa18;}
.brand-name {font-size:19px;font-weight:600;color:#f5f5f5;}
.muted {color:#9299a6;font-size:12px;}
.section-label {color:#9299a6;font-size:11px;letter-spacing:1.5px;font-weight:600;margin:18px 0 10px;}
.doc-card,.source-card {background:#111318;border:1px solid #29313e;border-radius:12px;padding:14px;margin:10px 0;overflow-wrap:anywhere;}
.ready {color:#86d5ad;font-size:12px;margin-top:6px;}
.topline {display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #20242b;padding-bottom:15px;color:#cbd5e1;font-size:14px;}
.hero {text-align:center;padding:48px 12px 26px;}
.hero .logo {margin:0 auto 22px;width:58px;height:58px;font-size:32px;}
.hero h1 {font-size:clamp(26px,4vw,42px);font-weight:600;letter-spacing:-1.5px;color:#f5f5f5;margin:0 0 10px;}
.hero p {color:#9299a6;font-size:15px;}
.tag {display:inline-block;font-size:11px;padding:4px 10px;border-radius:7px;border:1px solid #294c70;color:#93c5fd;background:#102036;}
.general {color:#e5bf83;border-color:#59492f;background:#211b12;}
.meter {height:5px;border-radius:5px;background:#222831;overflow:hidden;margin:8px 0 18px;}
.meter div {height:100%;background:#60a5fa;border-radius:5px;}
.source-label {font-size:11px;letter-spacing:.8px;color:#93c5fd;margin-bottom:8px;}
.source-quote {white-space:pre-wrap;color:#d1d5db;font-size:13px;line-height:1.6;}
[data-testid="stSpinner"] {color:#93c5fd;}
@media(prefers-reduced-motion:reduce){*{transition:none!important;}}
</style>''', unsafe_allow_html=True)


def show_reply(reply):
    for p in reply["parts"]:
        if p["source"] == "pdf":
            page = f', page {int(p["page"])}' if p.get("page") else ""
            st.markdown(f'<span class="tag">PDF{page}</span>', unsafe_allow_html=True)
        elif p["source"] == "general":
            st.markdown('<span class="tag general">General knowledge</span>', unsafe_allow_html=True)
        st.markdown(p["text"])
    score = reply["score"]
    if score is not None:
        width = max(0, min(100, float(score)))
        st.markdown(f'**{score}% from your PDF** (estimate)'
                    f'<div class="meter"><div style="width:{width}%"></div></div>', unsafe_allow_html=True)
    quotes = [p for p in reply["parts"] if p["source"] == "pdf" and p.get("quote")]
    if quotes:
        with st.expander("From your document · Supporting sources"):
            for i, p in enumerate(quotes, 1):
                page = html.escape(str(p.get("page") or "Unknown"))
                quote = html.escape(str(p["quote"]))
                st.markdown(f'<div class="source-card"><div class="source-label">SOURCE {i:02d} · PAGE {page}</div><div class="source-quote">{quote}</div></div>', unsafe_allow_html=True)


st.session_state.setdefault("messages", [])
with st.sidebar:
    st.markdown('<div class="brand"><div class="logo">✦</div><div><div class="brand-name">Document AI</div><div class="muted">Intelligent workspace</div></div></div><div class="section-label">SOURCES</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Upload a PDF", type="pdf")
    file_key = (uploaded.name, uploaded.size) if uploaded else None
    if st.session_state.get("file_key") != file_key:
        st.session_state.pop("pages", None)
        st.session_state.messages = []
        if uploaded:
            with st.spinner("Reading your PDF..."):
                with tempfile.TemporaryDirectory() as tmp:
                    path = os.path.join(tmp, "upload.pdf")
                    with open(path, "wb") as f:
                        f.write(uploaded.getbuffer())
                    pages = load_pdf(path)
            if pages:
                st.session_state.pages = pages
        st.session_state.file_key = file_key
    pages = st.session_state.get("pages")
    if uploaded and not pages:
        st.error("No text found. This may be a scanned PDF (images only).")
    if pages:
        name = html.escape(uploaded.name)
        st.markdown(f'<div class="doc-card"><span class="tag">PDF</span><p style="margin:10px 0 0;color:#f5f5f5">{name}</p><div class="ready">● Ready · {len(pages)} pages with text</div></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-label">WORKSPACE</div>', unsafe_allow_html=True)
        if st.button("Clear conversation", use_container_width=True):
            st.session_state.messages = []
        with st.expander("Extracted text"):
            st.text("\n\n".join(p["text"] for p in pages))
    else:
        st.caption("No document loaded yet.")

st.markdown('<div class="topline"><span>Workspace</span><span class="tag">RAG powered</span></div>', unsafe_allow_html=True)
picked = None
if not st.session_state.messages:
    st.markdown('<div class="hero"><div class="logo">✦</div><h1>Understand anything.</h1><p>Your documents. Your questions. Clear answers.</p></div>', unsafe_allow_html=True)
if not pages:
    st.info("Upload a PDF in the sidebar to start. On a phone, open it with the arrow at the top left.")
elif not st.session_state.messages:
    st.markdown('<div class="section-label">START EXPLORING</div>', unsafe_allow_html=True)
    for s in ["Summarize this PDF", "Make exam notes", "What is this document about?"]:
        if st.button(s, use_container_width=True):
            picked = s

for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar=":material/auto_awesome:" if m["role"] == "assistant" else None):
        if "reply" in m:
            show_reply(m["reply"])
        else:
            st.markdown(m["content"])

typed = st.chat_input("Ask anything about your document...", disabled=not pages)
question = typed or picked
if question:
    history = list(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = answer(question, pages, history)
        show_reply(reply)
    content = "\n\n".join(p["text"] for p in reply["parts"])
    st.session_state.messages.append({"role": "assistant", "content": content, "reply": reply})
    st.rerun()
