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

## Initial product scope

1. Video Learning Studio (first priority).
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

## Video Learning: required behaviour

A course lesson is not just a transcript. Trading instruction often depends on chart drawings, candles, price levels, indicators, order-flow panels and instructor cursor actions. The ingestion pipeline must synchronize:
- Audio transcript with word/segment timestamps.
- Scene boundaries and selected video frames.
- OCR text, chart labels and visible indicator values.
- Visual descriptions and chart-state observations.
- Instructor explanations and extracted rule candidates.

Every extracted rule must link back to source video timestamps and supporting transcript/frame evidence. Uncertain values must remain unknown rather than being guessed.

## Repository principles

- Build in small, testable milestones.
- Preserve source attribution and third-party license notices.
- Do not copy third-party repositories wholesale without reviewing their license and dependencies.
- Do not download or process course content in ways that violate access controls or the rights granted by the course owner.
- Never store broker secrets in source control.
- Keep live execution disabled until compliance, broker integration, validation and risk gates are implemented and tested.

## Status

Project bootstrap. Video Learning Studio is the first engineering milestone.

See [Video Learning Architecture](docs/VIDEO_LEARNING_ARCHITECTURE.md).
