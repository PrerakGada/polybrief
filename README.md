# PolyBrief

> Multi-document summarization with **explainable topic-relevance**, hybrid extractive→abstractive summaries, and local RAG chat. Fully on-device — no API keys, no data leaves your machine.

<p>
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-blue?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=000">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white">
  <img alt="Tailwind" src="https://img.shields.io/badge/Tailwind-3-06B6D4?logo=tailwindcss&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
</p>

---

## What it does

Upload a stack of documents (PDF / DOCX / TXT). PolyBrief decides whether they're really about the same thing, then summarizes accordingly:

- **All on one topic** → one combined summary, 100–150 words.
- **Mixed bag** → clusters them and writes a separate summary per topic.

Then you can **chat with the corpus** — ask questions, get answers with inline citations back to the source documents and pages.

The relevance decision isn't a black box: three independent NLP methods vote on every document pair, and the UI shows you exactly what each one thought.

## Why I built it

Most summarizers blindly concatenate inputs and pray for the best. I wanted one that:

1. **Reasons about whether documents belong together** before summarizing — and shows its work.
2. **Stays on-device** — runs on a laptop, no OpenAI/Gemini keys, nothing sent to the cloud.
3. **Has analytics good enough to defend its decisions** — similarity heatmap, per-method scores, source-grounded extracted sentences.

## Features

| | |
|---|---|
| **Ensemble relevance** | Sentence-BERT cosine + TF-IDF cosine + LDA topic distributions (Jensen-Shannon) vote on each pair. Majority wins → connected-components clustering. |
| **Hybrid summarization** | TextRank picks the most informative sentences, then `distilbart-cnn-12-6` rewrites them into fluent prose, constrained to 100–150 words. |
| **RAG chat with citations** | FAISS index over document chunks; answers cite `[doc, page]` and the snippets pop up on hover. Toggle between `flan-t5-base` (default, embedded) and `phi3:mini` via Ollama. |
| **ROUGE evaluation** | Built-in evaluation page runs the full pipeline over bundled reference datasets and reports ROUGE-1 / 2 / L. |
| **Visual analytics** | Similarity heatmap, per-method breakdown table, key-sentences drawer, document statistics. |
| **Stage-level pipeline view** | Watch parsing → relevance → clustering → summarizing → indexing happen live with progress per stage. |
| **History** | Re-open any past job; results, summaries, and chat are persisted. |
| **Dark mode** | Because of course. |

## Quickstart — one command

**Prerequisites** (install once):

- [Python 3.11+](https://www.python.org/downloads/)
- [Node.js 18+](https://nodejs.org/en/download)

**macOS / Linux**
```bash
./start.sh
```

**Windows**

Double-click `start.bat` (or run it from PowerShell / Command Prompt).

The script handles everything: virtualenv, dependencies, model downloads (~1.5GB on first run, cached after), starting both servers, and opening the browser. Re-runs skip what's already set up — typically under 10 seconds.

Stop with **Ctrl-C** (macOS/Linux) or close the spawned server windows (Windows).

## Optional: better RAG answers via Ollama

`flan-t5-base` (~250MB) ships locally and works fine. For sharper RAG answers, install Ollama and pull a small instruction-tuned model:

```bash
brew install ollama          # or download from https://ollama.com
ollama serve &
ollama pull phi3:mini
```

PolyBrief auto-detects Ollama on startup. If it's running, the chat page unlocks the **Phi-3** toggle.

## Architecture

```
              Upload (PDF/DOCX/TXT)
                       │
                       ▼
              ┌──────────────────┐
              │  Parsing         │  PyMuPDF · python-docx · UTF-8
              └────────┬─────────┘
                       │
                       ▼
       ┌──────────────────────────────┐
       │  Relevance Ensemble (3 votes) │
       │   M1  Sentence-BERT cosine   │
       │   M2  TF-IDF cosine          │
       │   M3  LDA + Jensen-Shannon   │
       └────────┬─────────────────────┘
                ▼
       Majority-vote graph → connected components
                ▼
       1 cluster?  →  one combined summary
       N clusters? →  one summary per cluster
                ▼
       ┌──────────────────────────────┐
       │  Hybrid Summarization        │
       │   TextRank → distilbart      │
       │   100–150 word window        │
       └──────────────────────────────┘
                       +
       ┌──────────────────────────────┐
       │  RAG Index                   │
       │   chunk(200w, 50 overlap)    │
       │   → FAISS (IP, MiniLM)       │
       │   → flan-t5 / phi3 (Ollama)  │
       └──────────────────────────────┘
```

Full pipeline diagram in [`docs/architecture.md`](docs/architecture.md).

## Tech stack

**Backend** — Python 3.11 · FastAPI · uvicorn · SQLAlchemy · SQLite · pydantic v2 · PyMuPDF · python-docx · sentence-transformers · scikit-learn · gensim · sumy · transformers · PyTorch (MPS / CUDA / CPU) · FAISS · rouge-score · httpx

**Frontend** — Vite · React 18 · TypeScript (strict) · Tailwind CSS · shadcn/ui · TanStack Query · Recharts · Framer Motion · React Router

**Tooling** — pytest (34 tests) · Playwright (e2e smoke) · Makefile · cross-platform start scripts

## Project layout

```
PolyBrief/
├── backend/                 FastAPI app + NLP pipeline
│   ├── app/
│   │   ├── api/             health · jobs · chat · eval routers
│   │   ├── core/            file + job stores
│   │   ├── pipeline/        parsing, relevance, clustering, summarize, rag
│   │   ├── eval/            ROUGE module + bundled datasets
│   │   ├── config.py        pydantic-settings
│   │   ├── db.py            SQLAlchemy session
│   │   ├── models_api.py    pydantic response schemas
│   │   ├── models_db.py     SQLAlchemy ORM
│   │   └── main.py          FastAPI app factory
│   └── tests/               pytest suite + fixtures
├── frontend/                Vite + React 18 + TS
│   └── src/
│       ├── pages/           Upload · JobPipeline · Results · Chat · Evaluation · History
│       ├── components/      Heatmap · breakdown table · summary cards · drawer · ...
│       └── lib/             typed API client + types
├── scripts/                 model preloader
├── docs/                    architecture diagram
├── start.sh / start.bat     one-touch launchers
└── Makefile                 dev / test / e2e targets
```

## Development

```bash
make dev                # backend (:8000) + frontend (:5173)
make test               # fast unit tests
make test-with-models   # also runs model-loading tests (slow, downloads cached)
make e2e                # Playwright smoke (needs servers up)
```

Backend API docs auto-generated at `http://localhost:8000/docs`.

## Deployment notes

The default setup is local-first. To put it on the internet:

- **Frontend** → Vercel, with `VITE_API_BASE` set to your backend URL.
- **Backend** → Hugging Face Spaces (Docker, CPU). The Phi-3 toggle stays disabled on Spaces since Ollama isn't part of the runtime.

## License

MIT — see [`LICENSE`](LICENSE).
