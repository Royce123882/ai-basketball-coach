"""
Pydantic schemas for Shooting Coach (Option A) API.
"""

from datetime import datetime
from typing import List, Optional

from app.models.shooting import FormCheckpoint, ShootingSessionStatus, ShotResult, ShotType
from pydantic import BaseModel, Field


# =============================================================================
# Form Analysis Schemas
# =============================================================================


class FormCheckpointScore(BaseModel):
    """Score and note for a single form checkpoint."""

    score: Optional[float] = Field(None, ge=0.0, le=1.0)
    note: Optional[str] = None


class FormAnalysis(BaseModel):
    """Complete form analysis across all checkpoints."""

    stance: Optional[FormCheckpointScore] = None
    elbow_alignment: Optional[FormCheckpointScore] = None
    release_point: Optional[FormCheckpointScore] = None
    follow_through: Optional[FormCheckpointScore] = None
    balance: Optional[FormCheckpointScore] = None
    rhythm: Optional[FormCheckpointScore] = None


# =============================================================================
# Shot Schemas
# =============================================================================


class ShotResponse(BaseModel):
    """Response schema for a single shot attempt."""

    id: int
    start_time: float
    end_time: float
    result: ShotResult
    shot_type: ShotType
    vision_description: Optional[str] = None
    confidence: float

    # Form scores
    stance_score: Optional[float] = None
    stance_note: Optional[str] = None
    elbow_alignment_score: Optional[float] = None
    elbow_alignment_note: Optional[str] = None
    release_point_score: Optional[float] = None
    release_point_note: Optional[str] = None
    follow_through_score: Optional[float] = None
    follow_through_note: Optional[str] = None
    balance_score: Optional[float] = None
    balance_note: Optional[str] = None
    rhythm_score: Optional[float] = None
    rhythm_note: Optional[str] = None

    overall_form_score: Optional[float] = None
    coaching_cue: Optional[str] = None

    class Config:
        from_attributes = True


class ShotSummary(BaseModel):
    """Condensed shot info for timeline display."""

    id: int
    start_time: float
    result: ShotResult
    overall_form_score: Optional[float] = None
    coaching_cue: Optional[str] = None

    class Config:
        from_attributes = True


# =============================================================================
# Drill Recommendation Schemas
# =============================================================================


class DrillRecommendationResponse(BaseModel):
    """Response schema for a drill recommendation."""

    id: int
    drill_name: str
    drill_description: str
    setup_instructions: Optional[str] = None
    addresses_issue: str
    form_checkpoint: Optional[FormCheckpoint] = None
    priority: int
    reps_per_session: int
    sessions_per_week: int
    confidence: float

    class Config:
        from_attributes = True


# =============================================================================
# Shooting Session Schemas
# =============================================================================


class ShootingSessionResponse(BaseModel):
    """Full response for a shooting session with all shots and drills."""

    id: int
    video_id: int
    status: ShootingSessionStatus
    progress: int
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    # Statistics
    total_shots: int
    shots_made: int
    shooting_percentage: Optional[float] = None

    # Miss patterns
    left_miss_count: int
    right_miss_count: int
    short_miss_count: int
    long_miss_count: int

    # Form assessment
    form_strengths: Optional[List[str]] = None
    form_weaknesses: Optional[List[str]] = None
    primary_focus: Optional[str] = None

    # Related data
    shots: List[ShotResponse] = []
    drill_recommendations: List[DrillRecommendationResponse] = []

    class Config:
        from_attributes = True


class ShootingSessionSummary(BaseModel):
    """Condensed session info for listing."""

    id: int
    video_id: int
    status: ShootingSessionStatus
    total_shots: int
    shots_made: int
    shooting_percentage: Optional[float] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ShootingSessionStartResponse(BaseModel):
    """Response when starting a new shooting analysis."""

    id: int
    video_id: int
    status: ShootingSessionStatus
    message: str

    class Config:
        from_attributes = True


# =============================================================================
# Miss Pattern Analysis
# =============================================================================


class MissPatternAnalysis(BaseModel):
    """Analysis of miss patterns across shots."""

    total_misses: int
    left_percentage: float
    right_percentage: float
    short_percentage: float
    long_percentage: float
    primary_miss_direction: Optional[str] = None
    pattern_confidence: float


# =============================================================================
# Shooting Session Report
# =============================================================================


class ShootingReportResponse(BaseModel):
    """Complete shooting session report with analysis."""

    session_id: int
    total_shots: int
    shots_made: int
    shooting_percentage: float

    # Miss pattern analysis
    miss_pattern: MissPatternAnalysis

    # Form summary
    form_strengths: List[str]
    form_weaknesses: List[str]
    primary_focus: str

    # Average form scores
    average_form_scores: FormAnalysis

    # Top coaching cues
    coaching_cues: List[str]

    # Drill recommendations (top 3)
    top_drills: List[DrillRecommendationResponse]

    class Config:
        from_attributes = True


# =============================================================================
# Coaching Cue Schema
# =============================================================================


class CoachingCue(BaseModel):
    """A short coaching cue (max 5 words)."""

    cue: str = Field(..., max_length=50)
    addresses: str
