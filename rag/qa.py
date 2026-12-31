# rag/qa.py: retrieves chunks and asks the LLM to answer from them only
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from rag.store import search

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"   
MAX_DISTANCE = 0.7           # chunks farther than this count as "not relevant"

SYSTEM = (
    "You answer questions using ONLY the numbered context provided. "
    "If the context does not contain the answer, reply exactly: "
    "'Not found in the document.' Keep answers short and clear."
)


def answer(question, k=4):
    hits = [h for h in search(question, k=k) if h["distance"] <= MAX_DISTANCE]
    if not hits:
        return {"answer": "Not found in the document.", "sources": []}

    context = "\n\n".join(
        f'[{i + 1}] (page {h["page"]}) {h["text"]}' for i, h in enumerate(hits)
    )
    prompt = f"Context:\n{context}\n\nQuestion: {question}"

    try:
        resp = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0.2),
        )
        text = resp.text
    except Exception as e:
        return {"answer": f"LLM error: {e}", "sources": []}

       if "not found in the document" in text.lower():
        return {"answer": "Not found in the document.", "sources": []}

    sources = sorted({(h["source"], h["page"]) for h in hits})
    return {"answer": text, "sources": sources}
    