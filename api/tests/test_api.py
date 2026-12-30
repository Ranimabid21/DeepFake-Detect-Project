import os
os.environ["DATABASE_URL"] = "postgresql://app:app@localhost:5433/deepfake_test"
os.environ["JWT_SECRET"] = "test-secret-with-at-least-32-characters"

import httpx
import pytest
from fastapi.testclient import TestClient
from db import engine
from main import app
from models import Base

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup(monkeypatch, tmp_path):
    assert engine.url.database == "deepfake_test"  # never wipe the real database
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    monkeypatch.setattr("routes.analyses.STORAGE", tmp_path)
    fake = {"verdict": "fake", "confidence": 0.9, "frame_scores": [0.8, 0.9],
            "frame_times": [0.0, 0.5], "model_version": "test"}
    monkeypatch.setattr("services.httpx.post", lambda *a, **k: httpx.Response(
        200, json=fake, request=httpx.Request("POST", "http://test")))


def login(email):
    body = {"email": email, "password": "Password123"}
    assert client.post("/api/auth/register", json=body).status_code in (200, 201)
    r = client.post("/api/auth/login", json=body)
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def upload(headers, name="a.mp4", mime="video/mp4"):
    return client.post("/api/analyses", headers=headers, files={"file": (name, b"x", mime)})


def test_login_required():
    assert client.get("/api/analyses").status_code == 401


def test_wrong_password():
    login("a@example.com")
    r = client.post("/api/auth/login", json={"email": "a@example.com", "password": "WrongPass123"})
    assert r.status_code == 401


def test_valid_upload():
    h = login("a@example.com")
    r = upload(h)
    assert r.status_code == 202
    data = client.get(f"/api/analyses/{r.json()['id']}", headers=h).json()
    assert data["status"] == "done"
    assert data["verdict"] == "fake"
    assert data["frame_times"] == [0.0, 0.5]


def test_invalid_file():
    assert upload(login("a@example.com"), "a.txt", "text/plain").status_code == 400


def test_timeout(monkeypatch):
    def too_slow(*args, **kwargs):
        raise httpx.ReadTimeout("too slow")
    monkeypatch.setattr("services.httpx.post", too_slow)
    h = login("a@example.com")
    task_id = upload(h).json()["id"]
    data = client.get(f"/api/analyses/{task_id}", headers=h).json()
    assert data["status"] == "error"
    assert data["error_message"] == "Analysis timed out"


def test_users_are_isolated():
    a, b = login("a@example.com"), login("b@example.com")
    task_id = upload(a).json()["id"]
    assert client.get(f"/api/analyses/{task_id}", headers=b).status_code == 404
    assert len(client.get("/api/analyses", headers=a).json()) == 1
    assert client.get("/api/analyses", headers=b).json() == []