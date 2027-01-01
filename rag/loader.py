# rag/loader.py: reads a PDF page by page as markdown, so tables keep their rows
import pymupdf4llm


def load_pdf(path):
    pages = []
    for number, page in enumerate(pymupdf4llm.to_markdown(path, page_chunks=True), 1):
        text = page["text"].strip()
        if text:
            pages.append({"text": text, "page": number})
    return pages
