from fastapi.testclient import TestClient

from app.main import app
from app.text_pipeline import clean_text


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
