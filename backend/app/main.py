from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from rq.job import Job
from rq.exceptions import NoSuchJobError
from .config import settings
from .queue import redis_connection, video_queue
from .storage import save_upload

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Course-video ingestion and timestamped trading lesson learning API.",
)


@app.get("/health")
def health():
    try:
        redis_connection.ping()
        queue_status = "connected"
    except Exception:
        queue_status = "unavailable"
    return {"status": "ok" if queue_status == "connected" else "degraded", "queue": queue_status}


@app.post("/api/v1/videos", status_code=status.HTTP_202_ACCEPTED)
async def upload_video(file: UploadFile = File(...), title: str | None = None):
    filename = Path(file.filename or "course-video.mp4").name
    extension = Path(filename).suffix.lower()
    if extension not in settings.allowed_extensions:
        raise HTTPException(415, f"Unsupported video type. Allowed: {sorted(settings.allowed_extensions)}")
    if file.size is not None and file.size > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"Video exceeds the {settings.max_upload_mb} MB upload limit.")

    job_id = str(uuid4())
    object_key = f"courses/{job_id}/{filename}"
    try:
        storage_uri = save_upload(file.file, object_key)
        job = video_queue.enqueue(
            "app.processor.process_video",
            job_id,
            storage_uri,
            title or Path(filename).stem,
            job_id=job_id,
            result_ttl=60 * 60 * 24 * 7,
            failure_ttl=60 * 60 * 24 * 7,
        )
    except Exception as exc:
        raise HTTPException(503, f"Could not queue video for processing: {str(exc)[:300]}") from exc
    finally:
        await file.close()

    return {
        "job_id": job.id,
        "status": "queued",
        "status_url": f"/api/v1/jobs/{job.id}",
        "message": "Upload accepted. Processing runs in the worker; poll status_url for the transcript.",
    }


@app.get("/api/v1/jobs/{job_id}")
def get_job(job_id: str):
    try:
        job = Job.fetch(job_id, connection=redis_connection)
    except NoSuchJobError:
        raise HTTPException(404, "Job not found or expired")
    result = job.result if job.is_finished else None
    error = job.exc_info[-2000:] if job.is_failed and job.exc_info else None
    return {
        "job_id": job.id,
        "status": "completed" if job.is_finished else "failed" if job.is_failed else "processing" if job.is_started else "queued",
        "result": result,
        "error": error,
    }


@app.get("/", include_in_schema=False)
def root():
    return FileResponse(Path(__file__).with_name("index.html"))
