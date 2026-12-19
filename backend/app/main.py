from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.getenv("SALTS_DATA_DIR", APP_DIR.parent.parent / "data")).resolve()
MEDIA_DIR = DATA_DIR / "media"
DB_PATH = DATA_DIR / "salts.db"
MAX_UPLOAD_BYTES = int(os.getenv("SALTS_MAX_UPLOAD_BYTES", str(2 * 1024 * 1024 * 1024)))
ALLOWED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}

DATA_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def db() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with db() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS lessons (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                stored_path TEXT NOT NULL,
                content_type TEXT,
                size_bytes INTEGER NOT NULL,
                status TEXT NOT NULL,
                duration_seconds REAL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                error TEXT
            )
            """
        )


def probe_video(lesson_id: str, stored_path: str) -> None:
    """Best-effort metadata probe. Full transcription/vision workers are a later milestone."""
    import shutil
    import subprocess

    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return
    try:
        result = subprocess.run(
            [
                ffprobe, "-v", "error", "-show_entries", "format=duration",
                "-of", "json", stored_path
            ],
            capture_output=True, text=True, timeout=30, check=True
        )
        payload: dict[str, Any] = json.loads(result.stdout)
        duration = float(payload.get("format", {}).get("duration", 0)) or None
        with db() as connection:
            connection.execute(
                "UPDATE lessons SET duration_seconds=?, status=?, updated_at=? WHERE id=?",
                (duration, "uploaded", utc_now(), lesson_id),
            )
    except Exception as exc:
        with db() as connection:
            connection.execute(
                "UPDATE lessons SET status=?, error=?, updated_at=? WHERE id=?",
                ("metadata_warning", str(exc)[:1000], utc_now(), lesson_id),
            )


class LessonResponse(BaseModel):
    id: str
    title: str
    original_filename: str
    content_type: str | None
    size_bytes: int
    status: str
    duration_seconds: float | None
    created_at: str
    error: str | None = None


app = FastAPI(
    title="Salts Awesome AI Trader",
    description="Video-first trading education and research platform",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("SALTS_CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    initialize_database()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "salts-video-learning-api"}


@app.get("/api/v1/lessons", response_model=list[LessonResponse])
def list_lessons() -> list[dict[str, Any]]:
    with db() as connection:
        rows = connection.execute(
            """SELECT id, title, original_filename, content_type, size_bytes,
                      status, duration_seconds, created_at, error
               FROM lessons ORDER BY created_at DESC"""
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/api/v1/lessons/{lesson_id}", response_model=LessonResponse)
def get_lesson(lesson_id: str) -> dict[str, Any]:
    with db() as connection:
        row = connection.execute(
            """SELECT id, title, original_filename, content_type, size_bytes,
                      status, duration_seconds, created_at, error
               FROM lessons WHERE id=?""",
            (lesson_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return dict(row)


@app.post("/api/v1/lessons/upload", response_model=LessonResponse, status_code=201)
async def upload_lesson(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str | None = None,
) -> dict[str, Any]:
    original_filename = Path(file.filename or "lesson").name
    extension = Path(original_filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported video extension. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    lesson_id = str(uuid.uuid4())
    destination = MEDIA_DIR / f"{lesson_id}{extension}"
    size = 0
    try:
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise HTTPException(status_code=413, detail="Video exceeds upload size limit")
                output.write(chunk)
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        await file.close()

    now = utc_now()
    lesson_title = (title or Path(original_filename).stem).strip()[:250] or "Untitled lesson"
    with db() as connection:
        connection.execute(
            """INSERT INTO lessons
               (id, title, original_filename, stored_path, content_type, size_bytes,
                status, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                lesson_id, lesson_title, original_filename, str(destination),
                file.content_type, size, "uploaded", now, now,
            ),
        )

    background_tasks.add_task(probe_video, lesson_id, str(destination))
    return {
        "id": lesson_id,
        "title": lesson_title,
        "original_filename": original_filename,
        "content_type": file.content_type,
        "size_bytes": size,
        "status": "uploaded",
        "duration_seconds": None,
        "created_at": now,
        "error": None,
    }
