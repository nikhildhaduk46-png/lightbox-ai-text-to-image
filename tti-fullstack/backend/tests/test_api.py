import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import generator
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def fake_model(monkeypatch):
    monkeypatch.setattr(generator, "_generate_api", lambda *a, **k: Image.new("RGB", (64, 64), "teal"))


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_models():
    data = client.get("/api/models").json()
    assert "api" in data["backends"] and "local" in data["backends"]
    assert data["backends"]["api"][0]["label"]


def test_generate_list_serve_delete():
    res = client.post("/api/generate", json={"prompt": "a red fox", "seed": 7})
    assert res.status_code == 200
    item = res.json()
    assert item["meta"]["seed"] == 7 and item["filename"].endswith("_7.png")

    assert client.get(item["url"]).status_code == 200  # image serve ho rahi hai
    names = [i["filename"] for i in client.get("/api/images").json()["images"]]
    assert item["filename"] in names

    assert client.delete(f"/api/images/{item['filename']}").status_code == 200
    assert client.delete(f"/api/images/{item['filename']}").status_code == 404


def test_empty_prompt():
    res = client.post("/api/generate", json={"prompt": "   "})
    assert res.status_code == 400


def test_bad_filename_delete():
    assert client.delete("/api/images/..%2F..%2Fsecret.png").status_code in (400, 404)
    assert client.delete("/api/images/bad.txt").status_code == 400


def test_helpers():
    assert generator.slugify("A Cat On Moon!!") == "a-cat-on-moon"
    assert generator.normalize_size(5000) == 1024
    assert generator.normalize_size(100) == 256
    assert generator.resolve_seed(42) == 42
