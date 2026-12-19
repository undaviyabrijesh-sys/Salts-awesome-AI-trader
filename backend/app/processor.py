from pathlib import Path
import subprocess
import tempfile
from typing import Any
from faster_whisper import WhisperModel
from scenedetect import open_video, SceneManager
from scenedetect.detectors import ContentDetector
from .config import settings
from .storage import download_to_local

_model: WhisperModel | None = None


def _whisper() -> WhisperModel:
    global _model
    if _model is None:
        _model = WhisperModel(
            settings.whisper_model,
            device=settings.whisper_device,
            compute_type=settings.whisper_compute_type,
        )
    return _model


def _extract_audio(video_path: str, audio_path: str) -> None:
    command = [
        "ffmpeg", "-y", "-i", video_path, "-vn", "-ac", "1",
        "-ar", "16000", "-c:a", "pcm_s16le", audio_path,
    ]
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode:
        raise RuntimeError(f"FFmpeg audio extraction failed: {completed.stderr[-1500:]}")


def _detect_scenes(video_path: str) -> list[dict[str, Any]]:
    try:
        video = open_video(video_path)
        manager = SceneManager()
        manager.add_detector(ContentDetector(threshold=27.0))
        manager.detect_scenes(video, show_progress=False)
        scenes = manager.get_scene_list()
        return [
            {"start_seconds": round(start.get_seconds(), 2), "end_seconds": round(end.get_seconds(), 2)}
            for start, end in scenes
        ]
    except Exception as exc:
        return [{"warning": f"Scene detection unavailable: {str(exc)[:240]}"}]


def process_video(job_id: str, storage_uri: str, title: str) -> dict[str, Any]:
    local_video = download_to_local(storage_uri)
    with tempfile.TemporaryDirectory(prefix="salts-video-") as temp_dir:
        audio_path = str(Path(temp_dir) / "audio.wav")
        _extract_audio(local_video, audio_path)
        segments, info = _whisper().transcribe(
            audio_path, beam_size=5, vad_filter=True, word_timestamps=True
        )
        transcript = []
        for segment in segments:
            words = [
                {"start": round(word.start, 2), "end": round(word.end, 2), "text": word.word}
                for word in (segment.words or [])
            ]
            transcript.append({
                "start_seconds": round(segment.start, 2),
                "end_seconds": round(segment.end, 2),
                "text": segment.text.strip(),
                "words": words,
            })
    scenes = _detect_scenes(local_video)
    return {
        "job_id": job_id,
        "title": title,
        "status": "completed",
        "language": info.language,
        "language_probability": round(info.language_probability, 3),
        "duration_seconds": round(info.duration, 2),
        "transcript": transcript,
        "scenes": scenes,
        "learning_note": "Transcript and scene boundaries are extracted. Chart OCR and visual interpretation are the next pipeline stage; do not treat instructor statements as verified trading rules.",
    }
