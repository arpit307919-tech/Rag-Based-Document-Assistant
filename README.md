# RAG-Based Document Assistant

An intelligent, hybrid Retrieval-Augmented Generation (RAG) application that allows users to interact with PDF documents through natural language.

Unlike traditional document-based chatbots that refuse to answer questions outside the provided context, this assistant combines document-grounded information with general knowledge while maintaining transparent source attribution.

The application also provides an estimated percentage of how much of each response comes from the uploaded document.

**Live Demo:** https://arpit-rag-doc-assistant.streamlit.app

---

## Key Features

### Intelligent Document Understanding

- Upload and interact with PDF documents.
- Ask questions using natural language.
- Generate summaries, exam notes, and explanations.
- Ask follow-up questions with conversational context.
- Retrieve relevant information using semantic search.
- Access extracted document text directly from the sidebar.

### Hybrid Answer Generation

Instead of simply responding with "Not found in the document", the assistant now uses a hybrid answer-generation approach.

- Prioritizes information from the uploaded PDF.
- Uses general knowledge when document context is insufficient.
- Distinguishes document-based information from general knowledge.
- Provides page-level citations for document-based answers.
- Displays an estimated document contribution percentage.
- Provides supporting excerpts from the original document.

The document contribution percentage represents an estimate of how much of the response is grounded in the uploaded PDF. It is not a measure of factual accuracy or model confidence.

### Modern User Interface

The application features a redesigned interface inspired by NotebookLM and Claude.

- Premium pure-black background.
- Subtle blue ambient glow.
- Minimalist and distraction-free design.
- Modern drag-and-drop PDF uploader.
- Dedicated document management sidebar.
- Document readiness and processing indicators.
- Rounded conversational messages.
- Individual source citation cards.
- Animated processing indicators.
- Inter typography.
- Suggested questions on the welcome screen.
- Smooth hover effects and transitions.
- Visual document contribution indicator.

---

## System Architecture

```text
PDF Upload
    |
    v
Text Extraction (PyMuPDF)
    |
    v
Overlapping Text Chunks
    |
    v
Sentence Transformer Embeddings
    |
    v
ChromaDB Vector Store
    |
    v
Semantic Retrieval
    |
    v
Gemini Answer Generation
    |
    v
Hybrid Response
    |
    +-- Document-Based Information
    +-- General Knowledge
    +-- Page-Level Citations
    +-- Estimated Document Contribution
    +-- Supporting Source Excerpts
```

---

## How It Works

### 1. Document Loading

PyMuPDF extracts text from the uploaded PDF page by page while preserving page numbers for source attribution.

### 2. Text Chunking

The extracted text is divided into overlapping chunks of approximately 500 characters to preserve context and improve retrieval.

### 3. Embedding Generation

The Sentence Transformers model `all-MiniLM-L6-v2` converts text chunks into numerical vector representations.

### 4. Vector Storage

Document embeddings are stored in ChromaDB, enabling efficient similarity-based retrieval.

### 5. Query Processing

The user's question is processed and rewritten when necessary using recent conversation history.

### 6. Semantic Retrieval

The question is converted into an embedding, and the most relevant document chunks are retrieved using vector similarity.

Chunks beyond the configured distance cutoff are discarded.

### 7. Hybrid Answer Generation

Gemini generates a response using relevant document context and supplements it with general knowledge when necessary.

### 8. Source Attribution

The application presents:

- Document-grounded information.
- General knowledge.
- Page-level citations.
- Supporting document excerpts.
- Estimated document contribution percentage.

This approach helps users distinguish between information supported by the uploaded document and information generated from general knowledge.

---

## Technology Stack

| Technology
| Python | Core application development |
| PyMuPDF | PDF text extraction |
| Sentence Transformers | Text embedding generation |
| all-MiniLM-L6-v2 | Semantic embedding model |
| ChromaDB | Vector storage and retrieval |
| Gemini API | Answer generation |
| Streamlit | Web application framework |
| HTML | Custom interface elements |
| CSS | UI styling, animations and visual effects |
| Git & GitHub | Version control |

---

## Evaluation

The project includes an evaluation script (`eval.py`) designed to measure retrieval performance, answer accuracy, and refusal behaviour.

### Baseline Evaluation

The original document-only RAG pipeline was evaluated on 13 questions:

- 8 answerable questions.
- 5 unanswerable questions.

| Metric | Baseline Result 

| Retrieval Hit Rate | 100% (8/8) |
| Answer Accuracy | 75% (6/8) |
| Correct Refusals | 100% (5/5) |

### Evaluation Insights

- Relevant document chunks were successfully retrieved for all 8 answerable questions.
- The assistant correctly answered 6 out of 8 answerable questions.
- All 5 unanswerable questions were correctly handled under the original refusal-based approach.

### Current Evaluation Status

The application has since transitioned from a strict document-only approach to a hybrid answer-generation system.

The baseline results are retained for reference and do not represent a new evaluation of the hybrid system.

Future evaluation will focus on:

- Retrieval relevance.
- Answer correctness.
- Source attribution accuracy.
- Document grounding.
- General knowledge accuracy.
- Document contribution estimation.
- Hallucination detection.

---

## Project Evolution

| Component | Previous Version | Current Version |


| Answer generation | Document-only | Hybrid RAG |
| Out-of-document queries | Refusal | General knowledge fallback |
| Source transparency | Page citations | Citations and source labels |
| Document contribution | Not available | Estimated percentage |
| User interface | Basic Streamlit | Custom premium dark UI |
| Document management | Basic uploader | Dedicated document workspace |
| Visual design | Standard interface | Black theme with subtle blue glow |


## Limitations

- Scanned PDFs are not supported because OCR is not implemented.
- Currently supports one uploaded PDF at a time.
- The vector database is shared between visitors.
- General knowledge responses may contain inaccuracies.
- Document contribution percentages are estimates rather than independently verified measurements.
- The baseline evaluation dataset is relatively small.
- The updated hybrid answer-generation system requires further evaluation.

---

## Future Roadmap

- [ ] Multi-document support.
- [ ] OCR support for scanned PDFs.
- [ ] User-specific vector database isolation.
- [ ] Larger and more diverse evaluation datasets.
- [ ] LLM-based answer evaluation.
- [ ] Improved document contribution estimation.
- [ ] Advanced retrieval and reranking techniques.
- [ ] Hallucination detection.
- [ ] Response latency optimization.
- [ ] Persistent conversation history.

---

## Author

**Arpit Jadon**

AI and Data Science enthusiast building intelligent applications using machine learning, large language models, and retrieval-augmented generation.

- [GitHub](https://github.com/arpit307919-tech)
- [LinkedIn](https://linkedin.com/in/arpit-jadon-ab208440a)
- [Live Demo](https://arpit-rag-doc-assistant.streamlit.app)

---

If you find this project useful, consider giving the repository a star.