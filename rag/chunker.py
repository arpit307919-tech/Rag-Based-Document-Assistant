# rag/chunker.py: splits page text into small overlapping chunks

def chunk_pages(pages, chunk_size=500, overlap=100):
    """Turn a list of pages into a list of smaller chunks."""
    chunks = []

    for p in pages:
        text = p["text"]
        start = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))

            # don't cut a word in half: step back to the last space
            if end < len(text):
                last_space = text.rfind(" ", start, end)
                if last_space > start:
                    end = last_space

            piece = text[start:end].strip()
            if piece:
                chunks.append({
                    "text": piece,
                    "page": p["page"],
                    "source": p["source"],
                    "chunk_id": len(chunks),
                })

            if end >= len(text):
                break
            start = max(end - overlap, start + 1)   # move forward, keeping some overlap

    return chunks