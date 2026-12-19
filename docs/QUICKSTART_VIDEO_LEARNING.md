# Salts Video Learning MVP

This is the first runnable milestone: upload an authorized course video, queue processing, extract timestamped speech, detect scene boundaries, and retrieve the result as JSON.

## Run locally

Requirements: Docker Desktop or Docker Engine with Compose.

```bash
cp .env.example .env
docker compose up --build
```

Open http://localhost:8000/docs. Upload a video using `POST /api/v1/videos`, then poll the returned `status_url`. API health: http://localhost:8000/health.

The first worker downloads the Whisper model on first use. The default is `small` on CPU; set `WHISPER_MODEL=medium` or use a GPU worker later for higher accuracy/speed.

## Cloud deployment

Deploy the API and worker as separate containers from the same backend Dockerfile. Provision:
- Redis with persistence and private networking.
- S3 bucket in AWS Mumbai (`ap-south-1`) with block-public-access enabled.
- IAM task/instance roles granting only `s3:PutObject` and `s3:GetObject` for the course prefix.
- Persistent Redis storage; worker compute sized for the selected Whisper model.
- TLS ingress to the API. Keep Redis private.

Set `S3_BUCKET`, `AWS_REGION=ap-south-1`, and `REDIS_URL` in both API and worker. Do not put AWS keys in GitHub or environment files; use the cloud platform's workload identity / IAM role.

## Current scope and honest limitations

- Implemented: video upload, Redis/RQ job queue, S3/local storage, audio extraction, Faster-Whisper transcript with word timestamps, scene boundary detection, job status API.
- Not yet implemented: OCR on slides/chart frames, visual chart interpretation, searchable course memory/RAG, question-answering UI, strategy extraction/review, backtesting integration.
- This MVP stores the completed job result in Redis for seven days. Production course-library persistence should move transcript/chunks/metadata into PostgreSQL and object storage.
- Only upload videos you own or are authorized to process. No DRM or paywall bypass.
- Extracted instructor statements are learning material, not validated trading rules. Nothing in this service can place orders.

## API

- `GET /health`
- `POST /api/v1/videos` multipart form field `file`, optional `title`
- `GET /api/v1/jobs/{job_id}`
