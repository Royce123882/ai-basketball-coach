import json
import logging
import os
import tempfile
from datetime import datetime

from app.config import get_settings
from app.db.database import get_db
from app.models.analysis import Analysis, AnalysisStatus, Feedback, Possession
from app.models.video import Video, VideoStatus
from app.schemas.analysis import AnalysisResponse, AnalysisStartResponse, SummaryResponse
from app.services.ai_reasoning import FeedbackItem, ReasoningService
from app.services.ai_vision import VisionService
from app.services.storage import StorageService
from app.services.video_processor import VideoProcessor
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

router = APIRouter()
settings = get_settings()


def get_storage_service() -> StorageService:
    return StorageService()


def get_video_processor() -> VideoProcessor:
    return VideoProcessor()


def get_vision_service() -> VisionService:
    return VisionService()


def get_reasoning_service() -> ReasoningService:
    return ReasoningService()


async def run_analysis(
    analysis_id: int,
    video_id: int,
    db: Session,
    storage: StorageService,
    processor: VideoProcessor,
    vision: VisionService,
    reasoning: ReasoningService
):
    """Background task to run full analysis pipeline."""
    try:
        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
        video = db.query(Video).filter(Video.id == video_id).first()

        if not analysis or not video:
            return

        # Update status: Extracting frames
        analysis.status = AnalysisStatus.EXTRACTING_FRAMES
        analysis.progress = 10
        db.commit()

        # Download video
        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(video.original_filename)[1],
            dir=settings.temp_video_dir
        )

        try:
            storage.download_to_file(video.storage_path, temp_file.name)

            # Segment video and extract frames
            segments = processor.process_video_segments(
                temp_file.name,
                segment_duration=settings.segment_duration_seconds,
                frame_fps=settings.frame_extraction_fps
            )

            analysis.progress = 30
            db.commit()

            # Update status: Analyzing with vision
            analysis.status = AnalysisStatus.ANALYZING_VISION
            db.commit()

            all_feedbacks: list[FeedbackItem] = []
            total_segments = len(segments)

            for i, segment in enumerate(segments):
                # Vision analysis
                vision_result = vision.analyze_frames(segment.frames)

                # Update status: Generating feedback
                if i == 0:
                    analysis.status = AnalysisStatus.GENERATING_FEEDBACK
                    db.commit()

                # Reasoning analysis
                reasoning_result = reasoning.analyze_possession(
                    vision_result.description
                )

                # Create possession record
                possession = Possession(
                    analysis_id=analysis_id,
                    possession_type=reasoning_result.possession_type,
                    start_time=segment.start_time,
                    end_time=segment.end_time,
                    vision_description=vision_result.description,
                    confidence=vision_result.confidence
                )
                db.add(possession)
                db.commit()
                db.refresh(possession)

                # Create feedback records
                for fb in reasoning_result.feedbacks:
                    feedback = Feedback(
                        possession_id=possession.id,
                        observation=fb.observation,
                        reason=fb.reason,
                        alternative=fb.alternative,
                        confidence=fb.confidence,
                        is_positive=fb.is_positive,
                        category=fb.category
                    )
                    db.add(feedback)
                    all_feedbacks.append(fb)

                db.commit()

                # Update progress
                progress = 30 + int((i + 1) / total_segments * 50)
                analysis.progress = progress
                db.commit()

            # Generate summary
            analysis.status = AnalysisStatus.GENERATING_SUMMARY
            analysis.progress = 85
            db.commit()

            summary = reasoning.generate_summary(all_feedbacks)

            analysis.summary_strengths = json.dumps(summary.get("strengths", []))
            analysis.summary_improvements = json.dumps(summary.get("improvements", []))
            analysis.summary_focus = summary.get("focus", "")

            # Complete
            analysis.status = AnalysisStatus.COMPLETED
            analysis.progress = 100
            analysis.completed_at = datetime.utcnow()
            db.commit()

        finally:
            os.unlink(temp_file.name)

    except Exception as e:
        logger.exception("Analysis error")
        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
        if analysis:
            analysis.status = AnalysisStatus.ERROR
            analysis.error_message = str(e)
            db.commit()


@router.post("/start/{video_id}", response_model=AnalysisStartResponse)
async def start_analysis(
    video_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    storage: StorageService = Depends(get_storage_service),
    processor: VideoProcessor = Depends(get_video_processor),
    vision: VisionService = Depends(get_vision_service),
    reasoning: ReasoningService = Depends(get_reasoning_service)
):
    """Start analysis for a video."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if video.status != VideoStatus.READY:
        raise HTTPException(
            status_code=400,
            detail=f"Video not ready for analysis. Current status: {video.status}"
        )

    # Check for existing analysis
    existing = db.query(Analysis).filter(
        Analysis.video_id == video_id,
        Analysis.status.not_in([AnalysisStatus.ERROR, AnalysisStatus.COMPLETED])
    ).first()

    if existing:
        return AnalysisStartResponse(
            id=existing.id,
            video_id=video_id,
            status=existing.status,
            message="Analysis already in progress"
        )

    # Create new analysis
    analysis = Analysis(
        video_id=video_id,
        status=AnalysisStatus.PENDING
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    # Run analysis in background
    background_tasks.add_task(
        run_analysis,
        analysis.id,
        video_id,
        db,
        storage,
        processor,
        vision,
        reasoning
    )

    return AnalysisStartResponse(
        id=analysis.id,
        video_id=video_id,
        status=analysis.status,
        message="Analysis started"
    )


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """Get analysis results."""
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    return analysis


@router.get("/{analysis_id}/summary", response_model=SummaryResponse)
async def get_summary(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """Get analysis summary report."""
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    if analysis.status != AnalysisStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Analysis not complete. Current status: {analysis.status}"
        )

    # Count feedbacks
    positive_count = 0
    improvement_count = 0
    for possession in analysis.possessions:
        for feedback in possession.feedbacks:
            if feedback.is_positive:
                positive_count += 1
            else:
                improvement_count += 1

    return SummaryResponse(
        analysis_id=analysis.id,
        strengths=json.loads(analysis.summary_strengths or "[]"),
        improvements=json.loads(analysis.summary_improvements or "[]"),
        focus=analysis.summary_focus or "",
        total_possessions=len(analysis.possessions),
        positive_feedback_count=positive_count,
        improvement_feedback_count=improvement_count
    )


@router.get("/video/{video_id}")
async def get_analyses_for_video(
    video_id: int,
    db: Session = Depends(get_db)
):
    """Get all analyses for a video."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    analyses = db.query(Analysis).filter(
        Analysis.video_id == video_id
    ).order_by(Analysis.created_at.desc()).all()

    return {
        "video_id": video_id,
        "analyses": [AnalysisResponse.model_validate(a) for a in analyses]
    }
