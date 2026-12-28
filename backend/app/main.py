import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .models import (
    ChunkProcessRequest,
    ChunkProcessResponse,
    CleanTextRequest,
    CleanTextResponse,
    VectorSearchRequest,
    VectorSearchResponse,
)
from .text_pipeline import chunk_text, clean_text
from .vector_store import LocalVectorIndex, load_vector_index, save_vector_index

app = FastAPI(title="LoopX Text & Vector Pipeline API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/clean", response_model=CleanTextResponse)
def clean_text_endpoint(payload: CleanTextRequest) -> CleanTextResponse:
    cleaned, stats = clean_text(payload.text)
    if not cleaned:
        raise HTTPException(status_code=400, detail="Text became empty after cleaning.")
    return CleanTextResponse(cleaned_text=cleaned, stats=stats)


@app.post("/api/chunk-vectorize", response_model=ChunkProcessResponse)
def chunk_and_vectorize_endpoint(payload: ChunkProcessRequest) -> ChunkProcessResponse:
    cleaned, stats = clean_text(payload.text)
    if not cleaned:
        raise HTTPException(status_code=400, detail="Text became empty after cleaning.")

    raw_chunks = chunk_text(
        cleaned_text=cleaned,
        doc_title=payload.doc_title.strip(),
        doc_type=payload.doc_type,
        chunk_size=payload.chunk_size,
        chunk_overlap=payload.chunk_overlap,
    )

    vector_index = LocalVectorIndex()
    vectorized_chunks = vector_index.index_chunks(raw_chunks)

    index_id = f"idx-{uuid.uuid4().hex[:10]}"
    save_vector_index(
        index_id=index_id,
        metadata={
            "doc_title": payload.doc_title.strip(),
            "doc_type": payload.doc_type,
        },
        index=vector_index,
    )

    return ChunkProcessResponse(
        index_id=index_id,
        doc_title=payload.doc_title.strip(),
        doc_type=payload.doc_type,
        cleaned_text=cleaned,
        stats=stats,
        chunks=vectorized_chunks,
        vocab_size=vector_index.vocab_size,
    )


@app.post("/api/search", response_model=VectorSearchResponse)
def search_vectors_endpoint(payload: VectorSearchRequest) -> VectorSearchResponse:
    loaded = load_vector_index(payload.index_id)
    if loaded is None:
        raise HTTPException(status_code=404, detail="Vector index not found. Process text first.")

    _, index = loaded
    results = index.search(payload.query, top_k=payload.top_k)

    return VectorSearchResponse(
        index_id=payload.index_id,
        query=payload.query,
        results=results,
    )
