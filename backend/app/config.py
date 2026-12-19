from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Salts Awesome AI Trader"
    environment: str = "development"
    redis_url: str = "redis://redis:6379/0"
    upload_dir: str = "/data/uploads"
    max_upload_mb: int = 2048
    allowed_video_extensions: str = ".mp4,.mov,.mkv,.webm,.m4v"
    aws_region: str = "ap-south-1"
    s3_bucket: str = ""
    whisper_model: str = "small"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_extensions(self) -> set[str]:
        return {item.strip().lower() for item in self.allowed_video_extensions.split(",")}


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
