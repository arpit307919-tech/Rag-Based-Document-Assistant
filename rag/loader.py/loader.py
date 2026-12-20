# this file is used to read the pdf text only 



import os
import re
import fitz

def load_pdf(path):
    """Return a list of {"text", "page", "source"}, one entry per page."""
    pages = []
    source = ...  # TODO 1: just the file name from the path (hint: os.path.basename)

    with fitz.open(path) as doc:
        for page in doc:
            text = page.get_text()
            text = ...  # TODO 2: collapse extra whitespace (hint: re.sub(r"\s+", " ", text).strip())

            if not text:
                continue  # skip empty pages (scanned or blank)

            pages.append({
                "text": text,
                "page": ...,  # TODO 3: human page number (hint: page.number + 1)
                "source": source,
            })
    return pages