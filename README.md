# PolyBrief

Multi-document summarizer with ensemble topic-relevance detection, hybrid extractive + abstractive summarization, RAG chat, and ROUGE evaluation. Built as a Masters project.

## Highlights
- **Ensemble relevance**: Sentence-BERT + TF-IDF + LDA vote per document pair to decide whether docs share a topic.
- **Hybrid summarization**: TextRank picks key sentences, distilbart-cnn-12-6 rewrites them, constrained to 100–150 words.
- **RAG chat**: Ask questions over the uploaded corpus; toggle between local Flan-T5-base and Ollama-served Phi-3-mini.
- **Analytics**: similarity heatmap, per-method breakdown table, extracted key sentences, document statistics.
- **ROUGE evaluation**: bundled mini-datasets, ROUGE-1/2/L scores per doc and averaged.

## Quickstart — one command

**Prerequisites** (install once):
- Python 3.11 or newer — https://www.python.org/downloads/
- Node.js 18 or newer — https://nodejs.org/en/download

**macOS / Linux**

```bash
./start.sh
```

**Windows**

Double-click `start.bat` (or run it from PowerShell / Command Prompt).

The script will:
1. Create the Python virtualenv and install backend deps.
2. Install frontend npm deps.
3. Copy `.env` files from `.env.example` if missing.
4. Pre-download all ML models (~1.5GB the first time, then cached forever):
   - `all-MiniLM-L6-v2` (~90MB)
   - `distilbart-cnn-12-6` (~600MB)
   - `google/flan-t5-base` (~250MB)
5. Start the backend (http://localhost:8000) and frontend (http://localhost:5173).
6. Open the app in your browser.

Re-runs skip everything that's already set up — typical second-run startup is under 10 seconds.

Stop with Ctrl-C (macOS/Linux) or close the spawned server windows (Windows).

## Manual quickstart

If you'd rather wire it up yourself:

```bash
# backend
cd backend
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000

# frontend (new terminal)
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173.

## Optional: Phi-3 mini via Ollama

```bash
brew install ollama
ollama serve &
ollama pull phi3:mini
```

The chat page will auto-detect Ollama and unlock the Phi-3 toggle.

## Tests

```bash
make test                # fast unit tests
make test-with-models    # includes model-loading smoke tests (slow)
make e2e                 # Playwright (requires backend + frontend running)
```

## Project structure

See `docs/architecture.md` for the full pipeline diagram.

## Deployment

- **Local demo**: `make dev`.
- **Frontend on Vercel** with `VITE_API_BASE` pointing to a backend Space.
- **Backend on Hugging Face Spaces** (CPU). Build the Docker image from `backend/`. Phi-3 toggle is hidden on the Spaces deployment.
