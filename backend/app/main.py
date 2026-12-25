from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .models import CleanTextRequest, CleanTextResponse
from .text_pipeline import clean_text

app = FastAPI(title="LoopX Text Processing API", version="0.1.0")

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
