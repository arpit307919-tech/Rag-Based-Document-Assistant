# rag/store.py: embeds chunks and stores/searches them in ChromaDB
import chromadb
from sentence_transformers import SentenceTransformer


_model = SentenceTransformer("all-MiniLM-L6-v2")
_client = chromadb.PersistentClient(path="chroma_db")
_collection = _client.get_or_create_collection(
    "documents", metadata={"hnsw:space": "cosine"}
)


def index_chunks(chunks):
    """Embed every chunk and save it in ChromaDB."""
    texts = [c["text"] for c in chunks]
    embeddings = _model.encode(texts).tolist()
    _collection.upsert(
        ids=[f'{c["source"]}-{c["chunk_id"]}' for c in chunks],
        documents=texts,
        embeddings=embeddings,
        metadatas=[{"page": c["page"], "source": c["source"]} for c in chunks],
    )
    return len(chunks)


def search(query, k=4):
    """Return the k chunks closest in meaning to the query."""
    q_embedding = _model.encode([query]).tolist()
    res = _collection.query(query_embeddings=q_embedding, n_results=k)

    hits = []
    for text, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        hits.append({
            "text": text,
            "page": meta["page"],
            "source": meta["source"],
            "distance": round(dist, 3),
        })
    return hits

def reset():
    """Clear the database so a new PDF starts fresh."""
    global _collection
    _client.delete_collection("documents")
    _collection = _client.get_or_create_collection(
        "documents", metadata={"hnsw:space": "cosine"}
    )
    