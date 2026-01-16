from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str

    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_public_endpoint: str = ""  # Public URL for browser access (defaults to minio_endpoint)
    minio_access_key: str
    minio_secret_key: str
    minio_bucket: str = "videos"
    minio_secure: bool = False

    # OpenAI
    openai_api_key: str = ""

    # Video Processing
    temp_video_dir: str = "/tmp/videos"
    frame_extraction_fps: float = 1.0
    segment_duration_seconds: int = 10

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
