
from rag.loader import load_pdf

pages = load_pdf("data/fs.pdf")

print("Total extracted pages:", len(pages))
print(pages[0])
