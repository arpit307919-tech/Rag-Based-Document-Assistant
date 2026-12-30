from pathlib import Path
from rag.loader import load_pdf
from rag.chunker import chunk_pages

BASE_DIR = Path(__file__).parent
pages = load_pdf(BASE_DIR / "data" / "fs.pdf")
chunks = chunk_pages(pages)

print("Pages:", len(pages), "| Chunks:", len(chunks))
for c in chunks[:3]:
    print(c["chunk_id"], c["page"], "|", c["text"], "\n")