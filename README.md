# Salts Awesome AI Trader

An AI-first trading research and execution platform for Indian markets and Delta Exchange.

## Product principle

The first major capability is **Video Learning**: the owner teaches the system using trading courses and videos. The system must understand both what the instructor says and what appears on screen, preserve exact timestamps, turn explanations into structured and reviewable trading concepts, and test those concepts against market data before they can influence live trading.

The AI must distinguish:
- What a course instructor claims.
- What the system extracted from the lesson.
- What has been independently tested.
- What has passed out-of-sample and paper-trading validation.

No strategy becomes live merely because it appears in a video or an LLM proposes it.

## Current milestone: Video Learning foundation

The first backend slice is now in the repository:
- FastAPI application and health endpoint.
- Video upload endpoint with extension and size checks.
- SQLite lesson metadata registry for local development.
- Local media storage for development.
- Best-effort FFprobe duration extraction.
- API endpoints to list and inspect uploaded lessons.
- Smoke tests for health and invalid upload rejection.

This is an ingestion foundation, not yet the complete AI video-learning pipeline. Transcription, OCR, vision analysis, timestamp alignment, semantic retrieval and strategy extraction are subsequent steps.

## Run locally

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn backend.app.main:app --reload
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Open API documentation at http://127.0.0.1:8000/docs.

### First endpoints

- `GET /health`
- `POST /api/v1/lessons/upload`
- `GET /api/v1/lessons`
- `GET /api/v1/lessons/{lesson_id}`

Uploaded media and SQLite metadata are stored under the local `data/` directory by default. This is for development only; production will use durable object storage and a managed database.

## Planned product scope

1. Video Learning Studio.
2. Trading knowledge library with timestamped evidence.
3. Strategy hypothesis and specification builder.
4. Historical backtesting and validation.
5. Indian-market and Delta Exchange market-data adapters.
6. Paper trading, risk controls and broker execution.
7. Autonomous strategy promotion only after explicit, measurable validation gates.

## Planned architecture

- Backend: Python, FastAPI, Pydantic, asynchronous workers.
- Frontend: React + TypeScript.
- Persistence: PostgreSQL; pgvector for semantic retrieval.
- Media/object storage: S3-compatible object storage.
- Video processing: FFmpeg, faster-whisper, PySceneDetect and OCR.
- AI: replaceable language and vision model providers behind internal interfaces.
- Trading: one strategy contract shared by research, backtest, paper and live runtimes.
- Safety: deterministic risk service and broker-side constraints independent of the AI.

## Repository principles

- Build in small, testable milestones.
- Preserve source attribution and third-party license notices.
- Do not copy third-party repositories wholesale without reviewing their license and dependencies.
- Do not download or process course content in ways that violate access controls or the rights granted by the course owner.
- Never store broker secrets in source control.
- Keep live execution disabled until compliance, broker integration, validation and risk gates are implemented and tested.

## Documentation

- [Video Learning Architecture](docs/VIDEO_LEARNING_ARCHITECTURE.md)
- [Open-source Trading Engine Evaluation](docs/OPEN_SOURCE_TRADING_ENGINE_EVALUATION.md)
