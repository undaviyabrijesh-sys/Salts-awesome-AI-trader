from fastapi.testclient import TestClient

from backend.app.main import app, initialize_database


def test_health():
    initialize_database()
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_rejects_non_video_upload():
    initialize_database()
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/lessons/upload",
            files={"file": ("notes.txt", b"not a video", "text/plain")},
        )
    assert response.status_code == 415
