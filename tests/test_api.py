from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_status_endpoint():
    res = client.get("/api/status")
    assert res.status_code == 200
    data = res.json()
    assert "providers" in data
    assert "sarvam_stt" in data["providers"]
    assert "gemini" in data["providers"]
    assert "wispr" in data["providers"]


def test_sample_endpoint():
    res = client.get("/api/sample")
    assert res.status_code == 200
    data = res.json()
    assert data["is_sample"] is True
    assert "SAMPLE DATA" in data["label"]
    assert len(data["transcript"]) > 0
    assert len(data["summary"]) > 0


def test_summarize_missing_key_returns_503(monkeypatch):
    monkeypatch.setattr("backend.config.settings.gemini_api_key", "")
    res = client.post(
        "/api/summarize",
        json={"text": "Hello world", "instructions": "Summarize briefly"},
    )
    assert res.status_code == 503
    data = res.json()
    assert data["demo_available"] is True
    assert "GEMINI_API_KEY" in data["error"]


def test_frontend_index_served():
    res = client.get("/")
    assert res.status_code == 200
    assert "Saarify" in res.text
