from pathlib import Path
from rag.loader import load_pdf
from rag.chunker import chunk_pages
from rag.store import index_chunks, search

BASE_DIR = Path(__file__).parent
pages = load_pdf(BASE_DIR / "data" / "fs.pdf")
chunks = chunk_pages(pages)
print("Indexed:", index_chunks(chunks), "chunks")

for q in ["Who introduced the Fibonacci series to Europe?",
          "What is the capital of France?"]:
    print("\nQ:", q)
    for h in search(q, k=3):
        print(f'  page {h["page"]} | distance {h["distance"]} | {h["text"][:120]}')