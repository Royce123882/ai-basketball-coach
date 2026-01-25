"""
Shooting Coach API Endpoints (Option A)

API endpoints for shooting analysis:
- Start shooting analysis
- Get session results
- Get drill recommendations
"""

import json
import os
import tempfile
from datetime import datetime
from typing import List, Optional

from app.config import get_settings
from app.db.database import SessionLocal, get_db
from app.models.shooting import (
    DrillRecommendation,
    Shot,
    ShootingSession,
    ShootingSessionStatus,
    ShotResult,
)
from app.models.video import Video, VideoStatus
from app.schemas.shooting import (
    DrillRecommendationResponse,
    FormAnalysis,
    FormCheckpointScore,
    MissPatternAnalysis,
    ShootingReportResponse,
    ShootingSessionResponse,
    ShootingSessionStartResponse,
    ShootingSessionSummary,
    ShotResponse,
)
from app.services.shooting_processor import ShootingVideoProcessor
from app.services.shooting_reasoning import ShootingCoachService
from app.services.shooting_vision import ShootingVisionResult, ShootingVisionService
from app.services.storage import StorageService
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

router = APIRouter()
settings = get_settings()


def get_storage_service() -> StorageService:
    return StorageService()


def get_shooting_processor() -> ShootingVideoProcessor:
    return ShootingVideoProcessor()


def get_shooting_vision_service() -> ShootingVisionService:
    return ShootingVisionService()


def get_shooting_coach_service() -> ShootingCoachService:
    return ShootingCoachService()


def run_shooting_analysis(
    session_id: int,
    video_id: int,
    storage: StorageService,
    processor: ShootingVideoProcessor,
    vision: ShootingVisionService,
    coach: ShootingCoachService
):
    """Background task to run full shooting analysis pipeline."""
    # Create a new database session for the background task
    db = SessionLocal()
    try:
        session = db.query(ShootingSession).filter(ShootingSession.id == session_id).first()
        video = db.query(Video).filter(Video.id == video_id).first()

        if not session or not video:
            return

        # Update status: Extracting frames
        session.status = ShootingSessionStatus.EXTRACTING_FRAMES
        session.progress = 10
        db.commit()

        # Download video
        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(video.original_filename)[1],
            dir=settings.temp_video_dir
        )

        try:
            storage.download_to_file(video.storage_path, temp_file.name)

            # Validate for shooting analysis
            is_valid, error = processor.validate_shooting_clip(temp_file.name)
            if not is_valid:
                session.status = ShootingSessionStatus.ERROR
                session.error_message = error
                db.commit()
                return

            # Segment video for shot detection
            segments = processor.process_shooting_segments(temp_file.name)

            session.progress = 30
            db.commit()

            # Update status: Analyzing shots
            session.status = ShootingSessionStatus.ANALYZING_SHOTS
            db.commit()

            vision_results: List[ShootingVisionResult] = []
            total_segments = len(segments)

            # Counters for statistics
            shots_detected = 0
            shots_made = 0
            miss_left = 0
            miss_right = 0
            miss_short = 0
            miss_long = 0

            for i, segment in enumerate(segments):
                # Vision analysis for shot
                vision_result = vision.analyze_shot(segment.frames)
                vision_results.append(vision_result)

                if vision_result.shot_detected:
                    shots_detected += 1

                    # Create shot record
                    shot = Shot(
                        session_id=session_id,
                        start_time=segment.start_time,
                        end_time=segment.end_time,
                        result=vision_result.shot_result,
                        shot_type=vision_result.shot_type,
                        vision_description=vision_result.description,
                        confidence=vision_result.confidence,
                        # Form scores
                        stance_score=vision_result.stance.score,
                        stance_note=vision_result.stance.note,
                        elbow_alignment_score=vision_result.elbow_alignment.score,
                        elbow_alignment_note=vision_result.elbow_alignment.note,
                        release_point_score=vision_result.release_point.score,
                        release_point_note=vision_result.release_point.note,
                        follow_through_score=vision_result.follow_through.score,
                        follow_through_note=vision_result.follow_through.note,
                        balance_score=vision_result.balance.score,
                        balance_note=vision_result.balance.note,
                        rhythm_score=vision_result.rhythm.score,
                        rhythm_note=vision_result.rhythm.note,
                        overall_form_score=vision_result.overall_form_score,
                        coaching_cue=coach.generate_shot_cue(vision_result)
                    )
                    db.add(shot)

                    # Update counters
                    if vision_result.shot_result == ShotResult.MADE:
                        shots_made += 1
                    elif vision_result.shot_result == ShotResult.MISSED_LEFT:
                        miss_left += 1
                    elif vision_result.shot_result == ShotResult.MISSED_RIGHT:
                        miss_right += 1
                    elif vision_result.shot_result == ShotResult.MISSED_SHORT:
                        miss_short += 1
                    elif vision_result.shot_result == ShotResult.MISSED_LONG:
                        miss_long += 1

                db.commit()

                # Update progress
                progress = 30 + int((i + 1) / total_segments * 40)
                session.progress = progress
                db.commit()

            # Update session statistics
            session.total_shots = shots_detected
            session.shots_made = shots_made
            session.shooting_percentage = (
                (shots_made / shots_detected * 100) if shots_detected > 0 else None
            )
            session.left_miss_count = miss_left
            session.right_miss_count = miss_right
            session.short_miss_count = miss_short
            session.long_miss_count = miss_long
            db.commit()

            # Generate coaching feedback
            session.status = ShootingSessionStatus.GENERATING_FEEDBACK
            session.progress = 80
            db.commit()

            coach_result = coach.analyze_session(vision_results)

            session.form_strengths = json.dumps(coach_result.form_strengths)
            session.form_weaknesses = json.dumps(coach_result.form_weaknesses)
            session.primary_focus = coach_result.primary_focus

            # Create drill recommendations
            for drill in coach_result.drill_recommendations:
                drill_rec = DrillRecommendation(
                    session_id=session_id,
                    drill_name=drill.drill_name,
                    drill_description=drill.description,
                    setup_instructions=drill.setup_instructions,
                    addresses_issue=drill.addresses_issue,
                    form_checkpoint=drill.form_checkpoint,
                    priority=drill.priority,
                    reps_per_session=drill.reps_per_session,
                    sessions_per_week=drill.sessions_per_week,
                    confidence=drill.confidence
                )
                db.add(drill_rec)

            db.commit()

            # Complete
            session.status = ShootingSessionStatus.COMPLETED
            session.progress = 100
            session.completed_at = datetime.utcnow()
            db.commit()

        finally:
            os.unlink(temp_file.name)

    except Exception as e:
        print(f"Shooting analysis error: {e}")
        try:
            session = db.query(ShootingSession).filter(ShootingSession.id == session_id).first()
            if session:
                session.status = ShootingSessionStatus.ERROR
                session.error_message = str(e)
                db.commit()
        except Exception:
            pass  # Ignore errors during error handling
    finally:
        db.close()


@router.post("/start/{video_id}", response_model=ShootingSessionStartResponse)
async def start_shooting_analysis(
    video_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    storage: StorageService = Depends(get_storage_service),
    processor: ShootingVideoProcessor = Depends(get_shooting_processor),
    vision: ShootingVisionService = Depends(get_shooting_vision_service),
    coach: ShootingCoachService = Depends(get_shooting_coach_service)
):
    """Start shooting analysis for a video."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if video.status != VideoStatus.READY:
        raise HTTPException(
            status_code=400,
            detail=f"Video not ready for analysis. Current status: {video.status}"
        )

    # Check for existing session in progress
    existing = db.query(ShootingSession).filter(
        ShootingSession.video_id == video_id,
        ShootingSession.status.not_in([ShootingSessionStatus.ERROR, ShootingSessionStatus.COMPLETED])
    ).first()

    if existing:
        return ShootingSessionStartResponse(
            id=existing.id,
            video_id=video_id,
            status=existing.status,
            message="Shooting analysis already in progress"
        )

    # Create new session
    session = ShootingSession(
        video_id=video_id,
        status=ShootingSessionStatus.PENDING
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # Run analysis in background
    background_tasks.add_task(
        run_shooting_analysis,
        session.id,
        video_id,
        storage,
        processor,
        vision,
        coach
    )

    return ShootingSessionStartResponse(
        id=session.id,
        video_id=video_id,
        status=session.status,
        message="Shooting analysis started"
    )


@router.get("/{session_id}", response_model=ShootingSessionResponse)
async def get_shooting_session(
    session_id: int,
    db: Session = Depends(get_db)
):
    """Get shooting session results."""
    session = db.query(ShootingSession).filter(ShootingSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Shooting session not found")

    # Parse JSON fields
    form_strengths = json.loads(session.form_strengths) if session.form_strengths else None
    form_weaknesses = json.loads(session.form_weaknesses) if session.form_weaknesses else None

    return ShootingSessionResponse(
        id=session.id,
        video_id=session.video_id,
        status=session.status,
        progress=session.progress,
        created_at=session.created_at,
        completed_at=session.completed_at,
        error_message=session.error_message,
        total_shots=session.total_shots,
        shots_made=session.shots_made,
        shooting_percentage=session.shooting_percentage,
        left_miss_count=session.left_miss_count,
        right_miss_count=session.right_miss_count,
        short_miss_count=session.short_miss_count,
        long_miss_count=session.long_miss_count,
        form_strengths=form_strengths,
        form_weaknesses=form_weaknesses,
        primary_focus=session.primary_focus,
        shots=[ShotResponse.model_validate(s) for s in session.shots],
        drill_recommendations=[
            DrillRecommendationResponse.model_validate(d) for d in session.drill_recommendations
        ]
    )


@router.get("/{session_id}/report", response_model=ShootingReportResponse)
async def get_shooting_report(
    session_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed shooting session report."""
    session = db.query(ShootingSession).filter(ShootingSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Shooting session not found")

    if session.status != ShootingSessionStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Analysis not complete. Current status: {session.status}"
        )

    # Calculate miss pattern
    total_misses = (
        session.left_miss_count +
        session.right_miss_count +
        session.short_miss_count +
        session.long_miss_count
    )

    if total_misses > 0:
        miss_pattern = MissPatternAnalysis(
            total_misses=total_misses,
            left_percentage=session.left_miss_count / total_misses * 100,
            right_percentage=session.right_miss_count / total_misses * 100,
            short_percentage=session.short_miss_count / total_misses * 100,
            long_percentage=session.long_miss_count / total_misses * 100,
            primary_miss_direction=_get_primary_miss_direction(session),
            pattern_confidence=0.7
        )
    else:
        miss_pattern = MissPatternAnalysis(
            total_misses=0,
            left_percentage=0,
            right_percentage=0,
            short_percentage=0,
            long_percentage=0,
            primary_miss_direction=None,
            pattern_confidence=0
        )

    # Calculate average form scores
    avg_scores = _calculate_average_form_scores(session.shots)

    # Get coaching cues from shots
    coaching_cues = list(set(
        shot.coaching_cue for shot in session.shots
        if shot.coaching_cue
    ))[:5]

    # Get top 3 drills
    top_drills = sorted(
        session.drill_recommendations,
        key=lambda d: d.priority
    )[:3]

    return ShootingReportResponse(
        session_id=session.id,
        total_shots=session.total_shots,
        shots_made=session.shots_made,
        shooting_percentage=session.shooting_percentage or 0,
        miss_pattern=miss_pattern,
        form_strengths=json.loads(session.form_strengths or "[]"),
        form_weaknesses=json.loads(session.form_weaknesses or "[]"),
        primary_focus=session.primary_focus or "",
        average_form_scores=avg_scores,
        coaching_cues=coaching_cues,
        top_drills=[DrillRecommendationResponse.model_validate(d) for d in top_drills]
    )


@router.get("/video/{video_id}/sessions")
async def get_sessions_for_video(
    video_id: int,
    db: Session = Depends(get_db)
):
    """Get all shooting sessions for a video."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    sessions = db.query(ShootingSession).filter(
        ShootingSession.video_id == video_id
    ).order_by(ShootingSession.created_at.desc()).all()

    return {
        "video_id": video_id,
        "sessions": [ShootingSessionSummary.model_validate(s) for s in sessions]
    }


@router.get("/drills/library")
async def get_drill_library():
    """Get the built-in drill library."""
    from app.constants import DRILL_LIBRARY

    drills = []
    for key, drill in DRILL_LIBRARY.items():
        drills.append({
            "key": key,
            "name": drill["name"],
            "description": drill["description"],
            "setup": drill["setup"],
            "checkpoints": drill["checkpoints"],
            "reps": drill["reps"],
            "frequency": drill["frequency"]
        })

    return {"drills": drills}


def _get_primary_miss_direction(session: ShootingSession) -> Optional[str]:
    """Determine the primary miss direction."""
    misses = {
        "left": session.left_miss_count,
        "right": session.right_miss_count,
        "short": session.short_miss_count,
        "long": session.long_miss_count
    }

    if all(v == 0 for v in misses.values()):
        return None

    return max(misses, key=misses.get)


def _calculate_average_form_scores(shots: List[Shot]) -> FormAnalysis:
    """Calculate average form scores across all shots."""
    checkpoints = ["stance", "elbow_alignment", "release_point", "follow_through", "balance", "rhythm"]
    averages = {}

    for checkpoint in checkpoints:
        score_attr = f"{checkpoint}_score"
        scores = [getattr(s, score_attr) for s in shots if getattr(s, score_attr) is not None]

        if scores:
            averages[checkpoint] = FormCheckpointScore(
                score=sum(scores) / len(scores),
                note=None
            )
        else:
            averages[checkpoint] = None

    return FormAnalysis(**averages)
