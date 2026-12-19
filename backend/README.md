# Backend

## Requirements

- Python 3.11+
- FFmpeg/FFprobe recommended for video metadata probing

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn backend.app.main:app --reload
```

On Windows PowerShell, activate with:

```powershell
.venv\Scripts\Activate.ps1
```

API documentation: http://127.0.0.1:8000/docs

## First endpoints

- GET /health
- POST /api/v1/lessons/upload
- GET /api/v1/lessons
- GET /api/v1/lessons/{lesson_id}

Uploaded media and SQLite metadata are stored under the local data directory by default. This is a development foundation, not production object storage. Do not upload course content unless you have the right to process it.
