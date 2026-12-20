import fitz



from rag.loader import loader

pages = load_pdf("data/fs.pdf")
print(len(pages))
print(pages[0])