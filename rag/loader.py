
import os
import pymupdf

import re

def load_pdf(path):
    pages = []
    source = os.path.basename(path)

    with pymupdf.open(path) as doc:
        for page in doc:
            text = page.get_text()

            # Clean extra whitespace
            text = re.sub(r"\s+", " ", text).strip()

            if not text:
                continue

            pages.append({
                "text": text,
                "page": page.number + 1,
                "source": source
            })

    return pages
