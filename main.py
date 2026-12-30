from pathlib import Path
from rag.loader import load_pdf
from rag.chunker import chunk_pages
from rag.store import index_chunks
from rag.qa import answer

BASE_DIR = Path(__file__).parent
chunks = chunk_pages(load_pdf(BASE_DIR / "data" / "fs.pdf"))
index_chunks(chunks)

for q in ["Who introduced the Fibonacci series to Europe?",
          "What is the capital of France?"]:
    result = answer(q)
    print("\nQ:", q)
    print("A:", result["answer"])
    print("Sources:", result["sources"])
    