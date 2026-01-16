from datetime import datetime
from typing import Optional

from app.models.video import VideoStatus
from pydantic import BaseModel


class VideoCreate(BaseModel):
    filename: str
    original_filename: str
    storage_path: str


class VideoResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    storage_path: str
    status: VideoStatus
    duration: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    fps: Optional[float] = None
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    upload_time: datetime
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class VideoUploadResponse(BaseModel):
    id: int
    filename: str
    status: VideoStatus
    message: str
    stream_url: str

    class Config:
        from_attributes = True
