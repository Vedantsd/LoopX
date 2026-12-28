from fastapi.testclient import TestClient

from app.main import app
from app.text_pipeline import chunk_text, clean_text
from app.vector_store import LocalVectorIndex


client = TestClient(app)


def test_clean_text_strips_html_invisible_and_whitespace() -> None:
    raw = "<p>Hello\u200b   world\r\n\r\n\r\n• “Smart”   quote — test</p>"
    cleaned, stats = clean_text(raw)

    assert "<p>" not in cleaned
    assert "\u200b" not in cleaned
    assert "\r" not in cleaned
    assert '"Smart"' in cleaned
    assert "- " in cleaned
    assert stats.html_tags_stripped == 2
    assert stats.invisible_chars_removed == 1
    assert stats.cleaned_length < stats.original_length


def test_clean_endpoint() -> None:
    response = client.post(
        "/api/clean",
        json={"text": "<p>Requirement\u200b:   Must clean text cleanly.</p>\n• Bullet item"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "<p>" not in data["cleaned_text"]
    assert "\u200b" not in data["cleaned_text"]
    assert "- Bullet item" in data["cleaned_text"]
    assert data["stats"]["html_tags_stripped"] == 2


def test_chunk_text_preserves_sections() -> None:
    sample = "# Overview\nFirst paragraph with details.\n\n# API Design\nSecond paragraph with endpoint specs."
    chunks = chunk_text(sample, doc_title="Spec", doc_type="tech_spec", chunk_size=120, chunk_overlap=10)

    assert len(chunks) == 2
    assert chunks[0].section == "Overview"
    assert chunks[1].section == "API Design"


def test_vector_index_retrieves_relevant_chunk() -> None:
    sample = (
        "# Auth\nUsers authenticate via JWT bearer tokens.\n\n"
        "# Database\nPostgreSQL stores order line items and invoices."
    )
    chunks = chunk_text(sample, doc_title="Arch", doc_type="architecture", chunk_size=120, chunk_overlap=0)
    index = LocalVectorIndex()
    enriched = index.index_chunks(chunks)

    assert all(c.vector_dim > 0 for c in enriched)
    hits = index.search("JWT authentication tokens", top_k=1)
    assert len(hits) == 1
    assert "JWT" in hits[0].content


def test_chunk_vectorize_and_search_endpoints() -> None:
    doc = (
        "<h2>Authentication</h2>\n"
        "<p>All API routes must validate JWT access tokens.\u200b</p>\n\n"
        "# Storage Layer\n"
        "• PostgreSQL persists user accounts and audit logs.\n"
        "• Redis caches short-lived session metadata."
    )
    proc_resp = client.post(
        "/api/chunk-vectorize",
        json={
            "doc_title": "Backend Architecture",
            "doc_type": "architecture",
            "text": doc,
            "chunk_size": 160,
            "chunk_overlap": 20,
        },
    )
    assert proc_resp.status_code == 200
    proc_data = proc_resp.json()
    assert proc_data["index_id"].startswith("idx-")
    assert proc_data["vocab_size"] > 0
    assert len(proc_data["chunks"]) >= 2

    search_resp = client.post(
        "/api/search",
        json={
            "index_id": proc_data["index_id"],
            "query": "PostgreSQL audit logs",
            "top_k": 2,
        },
    )
    assert search_resp.status_code == 200
    search_data = search_resp.json()
    assert len(search_data["results"]) >= 1
    assert "PostgreSQL" in search_data["results"][0]["content"]
    assert search_data["results"][0]["score"] > 0
