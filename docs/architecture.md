# Architecture

```mermaid
flowchart TD
    A[Upload N docs] --> B[Parsing — PDF/DOCX/TXT]
    B --> C[Relevance ensemble<br/>M1: Sentence-BERT<br/>M2: TF-IDF<br/>M3: LDA]
    C --> D[Majority vote per pair]
    D --> E[Connected-components clustering]
    E --> F{1 cluster?}
    F -- yes --> G[Combined summary]
    F -- no --> H[Per-cluster summaries]
    G --> I[TextRank top-K sentences]
    H --> I
    I --> J[distilbart-cnn-12-6<br/>100–150 word target]
    B --> K[Chunker — 200 words, 50 overlap]
    K --> L[FAISS index<br/>per-job persistence]
    L --> M[RAG chat<br/>Flan-T5 / Phi-3]
```

## Process model

A single FastAPI process runs the API. Long-running NLP work happens in FastAPI's `BackgroundTasks`. The frontend polls `GET /api/jobs/{id}` every 500ms to drive the live pipeline view. Once the job reaches `ready`, the frontend navigates to the results page.

## Data layout

- SQLite at `backend/data/polybrief.db` holds job, stage, document, relevance-pair, cluster, summary, and chat-message rows.
- Filesystem at `backend/data/uploads/<job_id>/` stores originals plus a `.txt.cache` extraction next to each file.
- FAISS index at `backend/data/faiss/<job_id>/index.bin` with `chunks.json` for chunk metadata.
