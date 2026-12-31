# debug.py: shows distances for questions that returned "Not found"
from pathlib import Path
from rag.loader import load_pdf
from rag.chunker import chunk_pages
from rag.store import index_chunks, reset, search

BASE_DIR = Path(__file__).parent
reset()
index_chunks(chunk_pages(load_pdf(BASE_DIR / "data" / "fs.pdf")))

for q in ["What is naive recursion?",
          "What is matrix power?",
          "What are the useful properties of the Fibonacci series?",
          "What are the applications of the Fibonacci series in mathematics and physics?"]:
    print("\nQ:", q)
    for h in search(q, k=3):
        print(f'  dist {h["distance"]} | page {h["page"]} | {h["text"][:100]}')
        