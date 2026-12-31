# Rag-Based-Document-Assistant

Upload a PDF, ask questions in plain language, and get answers grounded in the document, with page citations. If the document has no answer, the assistant says **"Not found in the document"** instead of guessing.

**Live Demo:** https://arpit-rag-doc-assistant.streamlit.app

![alt text](<Screenshot 2027-01-01 034352.png>)

## How It Works

```text
PDF → Text Extraction → Overlapping Chunks → Embeddings → ChromaDB
Question → (Rewritten if it is a follow-up) → Nearest Chunks → Gemini → Answer + Sources
```

1. **Load:** PyMuPDF extracts text page by page and keeps page numbers.
2. **Chunk:** Each page is split into overlapping pieces of about 500 characters.
3. **Embed and Store:** Sentence Transformers (`all-MiniLM-L6-v2`) turns chunks into vectors saved in ChromaDB.
4. **Retrieve:** The question is embedded and the closest chunks are fetched. Chunks beyond a distance cutoff are discarded.
5. **Generate:** Gemini answers using only the retrieved context. If nothing relevant is found, the app refuses to answer.

## Features

- Page-level source citations.
- Follow-up questions, handled by rewriting the question using recent chat history.
- Refuses to answer when the document does not contain the answer.
- Web interface built with Streamlit.

## Tech Stack

- Python
- PyMuPDF
- Sentence Transformers
- ChromaDB
- Gemini API
- Streamlit

## Evaluation

The project includes an evaluation script (`eval.py`) that tests retrieval performance, answer accuracy, and the assistant's ability to correctly refuse unanswerable questions.

**Tested on 13 questions: 8 answerable and 5 unanswerable.**

| Metric | Result |
|---|---:|
| Retrieval Hit Rate | 100% (8/8) |
| Answer Accuracy | 75% (6/8) |
| Correct Refusals | 100% (5/5) |

**Evaluation Insights:**

- The retriever successfully found relevant document chunks for all 8 answerable questions.
- The assistant answered 6 out of 8 answerable questions correctly.
- All 5 unanswerable questions were correctly handled through refusal.

The results show strong retrieval performance and reliable refusal behaviour, while answer accuracy remains an area for further improvement.

## Run Locally

```bash
git clone https://github.com/arpit307919-tech/Rag-Based-Document-Assistant.git

cd Rag-Based-Document-Assistant

pip install -r requirements.txt

# Create a .env file containing:
GEMINI_API_KEY

python -m streamlit run app.py
```

## Limitations and Future Work

- Scanned PDFs are not supported (no OCR).
- One PDF at a time, and the database is shared between visitors.
- Evaluation uses keyword matching, which is strict; LLM-based grading could provide fairer evaluation.
- Improve answer accuracy through better retrieval and generation evaluation.
- Expand the evaluation dataset to test performance across different document types.

## Author

**Arpit Jadon**

- [GitHub](https://github.com/arpit307919-tech)
- [LinkedIn](https://linkedin.com/in/arpit-jadon-ab208440a)
- [Live Demo](https://arpit-rag-doc-assistant.streamlit.app)