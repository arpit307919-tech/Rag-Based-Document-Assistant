# rag/qa.py: retrieves chunks and asks the LLM to answer from them only
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from rag.store import search

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"   # the model name that worked for you in M4
MAX_DISTANCE = 0.7                # chunks farther than this count as "not relevant"
NOT_FOUND = "Not found in the document."

SYSTEM = (
    "You answer questions using ONLY the numbered context provided. "
    f"If the context does not contain the answer, reply exactly: '{NOT_FOUND}' "
    "Keep answers short and clear."
)


def rewrite_query(question, history):
    """Turn a follow-up question into a standalone one using recent chat."""
    if not history:
        return question

    convo = "\n".join(f'{m["role"]}: {m["content"]}' for m in history[-6:])
    prompt = (
        "Rewrite the user's last question so it makes sense on its own, "
        "using the conversation for context. Return ONLY the rewritten question. "
        "If it is already clear, return it unchanged.\n\n"
        f"Conversation:\n{convo}\n\nLast question: {question}"
    )
    try:
        resp = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0),
        )
        return resp.text.strip() or question
    except Exception:
        return question


def answer(question, history=None, k=4):
    standalone = rewrite_query(question, history)

    hits = [h for h in search(standalone, k=k) if h["distance"] <= MAX_DISTANCE]
    if not hits:
        return {"answer": NOT_FOUND, "sources": []}

    context = "\n\n".join(
        f'[{i + 1}] (page {h["page"]}) {h["text"]}' for i, h in enumerate(hits)
    )
    prompt = f"Context:\n{context}\n\nQuestion: {standalone}"

    try:
        resp = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0.2),
        )
        text = resp.text or ""
    except Exception as e:
        return {"answer": f"LLM error: {e}", "sources": []}

    if NOT_FOUND.lower() in text.lower():
        return {"answer": NOT_FOUND, "sources": []}

    sources = sorted({(h["source"], h["page"]) for h in hits})
    return {"answer": text, "sources": sources}