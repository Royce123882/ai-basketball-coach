import io
import os
import tempfile
import uuid

from app.config import get_settings
from app.constants import (
    ALLOWED_VIDEO_TYPES,
    DEMO_VIDEO_NAME,
    MAX_VIDEO_SIZE_BYTES,
    MAX_VIDEO_SIZE_MB,
)
from app.db.database import get_db
from app.models.video import Video, VideoStatus
from app.schemas.video import VideoResponse, VideoUploadResponse
from app.services.storage import StorageService
from app.services.video_processor import VideoProcessor
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

router = APIRouter()
settings = get_settings()


def get_storage_service() -> StorageService:
    return StorageService()


def get_video_processor() -> VideoProcessor:
    return VideoProcessor()


async def process_video_metadata(
    video_id: int,
    storage_path: str,
    db: Session,
    storage: StorageService,
    processor: VideoProcessor
):
    """Background task to process video metadata after upload."""
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            return

        video.status = VideoStatus.PROCESSING
        db.commit()

        # Download video temporarily
        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(video.original_filename)[1],
            dir=settings.temp_video_dir
        )

        try:
            storage.download_to_file(storage_path, temp_file.name)

            # Validate and get metadata
            is_valid, error = processor.validate_video(temp_file.name)
            if not is_valid:
                video.status = VideoStatus.ERROR
                video.error_message = error
                db.commit()
                return

            metadata = processor.get_video_metadata(temp_file.name)

            video.duration = metadata.duration
            video.width = metadata.width
            video.height = metadata.height
            video.fps = metadata.fps
            video.status = VideoStatus.READY
            db.commit()

        finally:
            os.unlink(temp_file.name)

    except Exception as e:
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            video.status = VideoStatus.ERROR
            video.error_message = str(e)
            db.commit()


@router.post("/upload", response_model=VideoUploadResponse)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    storage: StorageService = Depends(get_storage_service),
    processor: VideoProcessor = Depends(get_video_processor)
):
    """Upload a video file for analysis."""
    # Validate file type
    if file.content_type not in ALLOWED_VIDEO_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_VIDEO_TYPES)}"
        )

    # Check file size
    contents = await file.read()
    if len(contents) > MAX_VIDEO_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {MAX_VIDEO_SIZE_MB}MB."
        )

    # Reset file pointer
    await file.seek(0)

    try:
        # Upload to MinIO
        storage_path, filename = storage.upload_video(
            file.file,
            file.filename,
            file.content_type
        )

        # Create database record
        video = Video(
            filename=filename,
            original_filename=file.filename,
            storage_path=storage_path,
            status=VideoStatus.UPLOADED,
            file_size=len(contents),
            mime_type=file.content_type
        )
        db.add(video)
        db.commit()
        db.refresh(video)

        # Process metadata in background
        background_tasks.add_task(
            process_video_metadata,
            video.id,
            storage_path,
            db,
            storage,
            processor
        )

        return VideoUploadResponse(
            id=video.id,
            filename=video.filename,
            status=video.status,
            message="Video uploaded successfully. Processing metadata...",
            stream_url=f"/api/videos/{video.id}/stream"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: int,
    db: Session = Depends(get_db)
):
    """Get video metadata by ID."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@router.get("/{video_id}/stream")
async def stream_video(
    video_id: int,
    db: Session = Depends(get_db),
    storage: StorageService = Depends(get_storage_service)
):
    """Get a presigned URL for video streaming."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Get presigned URL from MinIO
    url = storage.get_video_url(video.storage_path)

    return {"url": url}


@router.delete("/{video_id}")
async def delete_video(
    video_id: int,
    db: Session = Depends(get_db),
    storage: StorageService = Depends(get_storage_service)
):
    """Delete a video and its associated data."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Delete from MinIO
    storage.delete_video(video.storage_path)

    # Delete from database (cascades to analyses)
    db.delete(video)
    db.commit()

    return {"message": "Video deleted successfully"}


@router.get("/")
async def list_videos(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """List all uploaded videos."""
    videos = db.query(Video).order_by(Video.upload_time.desc()).offset(skip).limit(limit).all()
    total = db.query(Video).count()

    return {
        "videos": [VideoResponse.model_validate(v) for v in videos],
        "total": total,
        "skip": skip,
        "limit": limit
    }


# Path to the demo video file
DEMO_VIDEO_PATH = "/app/samples/basketball-game.mp4"


@router.post("/demo", response_model=VideoUploadResponse)
async def load_demo_video(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    storage: StorageService = Depends(get_storage_service),
    processor: VideoProcessor = Depends(get_video_processor)
):
    """Load a demo video for testing the analysis pipeline."""
    try:
        # Check if demo video file exists
        if not os.path.exists(DEMO_VIDEO_PATH):
            raise HTTPException(
                status_code=404,
                detail="Demo video not found. Please run: cd backend/samples && ./download-samples.sh"
            )

        # Read video content
        with open(DEMO_VIDEO_PATH, "rb") as f:
            video_content = f.read()

        # Generate unique filename
        unique_filename = f"demo-{uuid.uuid4()}.mp4"
        storage_path = f"uploads/{unique_filename}"

        # Upload to MinIO
        storage.client.put_object(
            storage.bucket,
            storage_path,
            io.BytesIO(video_content),
            len(video_content),
            content_type="video/mp4"
        )

        # Create database record
        video = Video(
            filename=unique_filename,
            original_filename=DEMO_VIDEO_NAME,
            storage_path=storage_path,
            status=VideoStatus.UPLOADED,
            file_size=len(video_content),
            mime_type="video/mp4"
        )
        db.add(video)
        db.commit()
        db.refresh(video)

        # Process metadata in background
        background_tasks.add_task(
            process_video_metadata,
            video.id,
            storage_path,
            db,
            storage,
            processor
        )

        return VideoUploadResponse(
            id=video.id,
            filename=video.filename,
            status=video.status,
            message="Demo video loaded successfully. Processing metadata...",
            stream_url=f"/api/videos/{video.id}/stream"
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load demo video: {str(e)}"
        )
