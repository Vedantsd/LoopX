# LoopX

**LoopX** is a **Requirements to Development Optimization Platform** designed to transform raw project documentation into structured, actionable development intelligence.

---

## Project Concept & Roadmap

LoopX's full architecture is structured around turning unstructured specifications into agent-ready context:

1. **Text Ingestion & Cleaning** — Accept raw textual project requirements, specs, and notes, and normalize them in Python.
2. **Chunking & Vectorization** — Split cleaned documentation into section-aware chunks and store embeddings in a vector database.
3. **RAG Retrieval & Intelligence Generation** — Retrieve relevant context and use LLMs to generate development goals, task checklists, implementation roadmaps, and project-specific `skill.md` files for AI coding agents.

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

## Python Text Cleaning Pipeline

Implemented in `backend/app/text_pipeline.py` (`clean_text(raw_text: str)`), the cleaner applies the following steps in order and logs which operations ran:

1. **HTML Tag Removal**: Replaces block HTML tags (`<p>`, `<div>`, `<br>`, `<li>`, `<tr>`, `<h1>`–`<h6>`, `<section>`, `<article>`) with newlines, strips remaining tags, and unescapes HTML entities.
2. **Unicode Normalization**: Applies `unicodedata.normalize("NFKC", text)`.
3. **Invisible & Control Character Removal**: Strips zero-width characters (`\u200b`–`\u200f`, `\u202a`–`\u202e`, `\u2060`, `\ufeff`) and ASCII control characters (`\x00`–`\x08`, `\x0b`, `\x0c`, `\x0e`–`\x1f`, `\x7f`).
4. **Line-Ending & Non-Breaking Space Standardization**: Converts `\r\n` / `\r` to `\n` and `\xa0` to regular spaces.
5. **Punctuation Normalization**: Converts smart quotes (`“ ” ‘ ’`) to ASCII quotes (`" '`), em/en dashes (`— –`) to `-`, and ellipsis (`…`) to `...`.
6. **Bullet Normalization**: Converts Unicode bullets (`•`, `▪`, `◦`, `‣`, `⁃`, `●`, `○`) into standard Markdown `- ` list items.
7. **Per-Line Whitespace Cleanup**: Trims trailing spaces, caps leading indentation at 4 spaces, and collapses multiple internal whitespace runs into single spaces.
8. **Blank-Line Compaction**: Collapses 3+ consecutive newlines down to 2 (`\n\n`) and trims outer whitespace.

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