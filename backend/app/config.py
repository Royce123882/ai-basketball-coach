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

    # Google API (for Google Docs export)
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/export/oauth/callback"

    # OAuth callback base URL (where to redirect after OAuth)
    oauth_callback_base_url: str = "http://localhost:3000"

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
