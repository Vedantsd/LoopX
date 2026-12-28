# LoopX

**LoopX** is a **Requirements to Development Optimization Platform** designed to transform raw project documentation into structured, actionable development intelligence.

---

## Project Concept & Roadmap

1. **Text Ingestion & Cleaning *(Implemented)*** — Accept raw textual project requirements, specs, and notes, and normalize them in Python.
2. **Chunking & Vectorization *(Implemented)*** — Split cleaned documentation into section-aware overlapping chunks, compute L2-normalized TF-IDF vectors, persist vector indexes, and run cosine-similarity search.
3. **RAG Retrieval & Intelligence Generation *(Planned)*** — Use retrieved context with LLMs to generate development goals, task checklists, implementation roadmaps, and project-specific `skill.md` files for AI coding agents.

---

## Tech Stack

### Backend (`backend/`)
- **Python 3.12+**
- **FastAPI** (`fastapi>=0.115.0`)
- **Uvicorn** (`uvicorn[standard]>=0.32.0`)
- **Pydantic v2** (`pydantic>=2.9.0`)
- **Pytest** (`pytest>=8.3.0`)

### Frontend (`frontend/`)
- **React 19** (`react@^19.0.0`, `react-dom@^19.0.0`)
- **Vite 6** (`vite@^6.2.0`, `@vitejs/plugin-react@^4.3.4`)

---

## Pipeline Overview

### 1. Python Text Cleaning (`clean_text`)
Implemented in `backend/app/text_pipeline.py`:
1. Strips HTML tags while preserving block line breaks and unescaping entities.
2. Applies Unicode `NFKC` normalization.
3. Removes zero-width and ASCII control characters.
4. Standardizes line endings (`\r\n`/`\r` → `\n`) and non-breaking spaces.
5. Normalizes smart quotes, dashes, and ellipses.
6. Normalizes Unicode bullets (`•`, `▪`, `◦`, etc.) to Markdown `- ` bullets.
7. Compacts excessive inline whitespace, trims trailing spaces, and collapses 3+ blank lines.

### 2. Section-Aware Chunking (`chunk_text`)
Implemented in `backend/app/text_pipeline.py`:
- Detects Markdown `# Heading` and `Title:` section headers so chunks retain their section label.
- Splits oversized paragraphs at sentence and word boundaries up to `chunk_size` with configurable `chunk_overlap`.

### 3. TF-IDF Vector Index & Similarity Search (`LocalVectorIndex`)
Implemented in `backend/app/vector_store.py`:
- Tokenizes chunk metadata and content into unigrams and bigrams (filtering stop words).
- Computes L2-normalized TF-IDF vectors and extracts top terms per chunk.
- Persists vector indexes to `backend/data/indexes/<index_id>.json` (gitignored).
- Supports cosine-similarity retrieval with matched term attribution via `POST /api/search`.

---

## API Endpoints

- `GET /api/health` — Backend readiness check.
- `POST /api/clean` — Cleans raw text and returns `cleaned_text` + `stats`.
- `POST /api/chunk-vectorize` — Cleans text, splits into chunks, builds TF-IDF vectors, saves index, and returns `index_id`, `cleaned_text`, `stats`, `chunks`, and `vocab_size`.
- `POST /api/search` — Queries a saved `index_id` and returns top-k chunks ranked by cosine similarity with `matched_terms`.

---

## Setup & Running Locally (Windows PowerShell)

### 1. Backend Setup & Run
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup & Run
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open **`http://localhost:5173`** in your browser.

---

## Testing & Build Verification

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

```powershell
cd frontend
npm.cmd run build
```
