"""
Shooting Coach Models (Option A)

Database models for AI Shooting Coach feature:
- ShootingSession: A shooting practice session recording
- Shot: Individual shot attempt with form analysis
- DrillRecommendation: AI-generated drill recommendations based on patterns
"""

import enum
from datetime import datetime

from app.db.database import Base
from sqlalchemy import Boolean, Column, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship


class ShootingSessionStatus(str, enum.Enum):
    """Status of a shooting session analysis."""
    PENDING = "pending"
    EXTRACTING_FRAMES = "extracting_frames"
    ANALYZING_SHOTS = "analyzing_shots"
    GENERATING_FEEDBACK = "generating_feedback"
    COMPLETED = "completed"
    ERROR = "error"


class ShotResult(str, enum.Enum):
    """Outcome of a shot attempt."""
    MADE = "made"
    MISSED_LEFT = "missed_left"
    MISSED_RIGHT = "missed_right"
    MISSED_SHORT = "missed_short"
    MISSED_LONG = "missed_long"
    MISSED_UNKNOWN = "missed_unknown"
    UNKNOWN = "unknown"


class ShotType(str, enum.Enum):
    """Type of shot taken."""
    CATCH_AND_SHOOT = "catch_and_shoot"
    PULL_UP = "pull_up"
    FREE_THROW = "free_throw"
    FLOATER = "floater"
    POST_SHOT = "post_shot"
    LAYUP = "layup"
    UNKNOWN = "unknown"


class FormCheckpoint(str, enum.Enum):
    """Checkpoints for shooting form analysis."""
    STANCE = "stance"
    ELBOW_ALIGNMENT = "elbow_alignment"
    RELEASE_POINT = "release_point"
    FOLLOW_THROUGH = "follow_through"
    BALANCE = "balance"
    RHYTHM = "rhythm"


class ShootingSession(Base):
    """
    A shooting practice session containing multiple shot attempts.

    Links to a video and tracks overall session analysis status and patterns.
    """
    __tablename__ = "shooting_sessions"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    status = Column(Enum(ShootingSessionStatus), default=ShootingSessionStatus.PENDING)
    progress = Column(Integer, default=0)  # 0-100
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(String(1000), nullable=True)

    # Session statistics
    total_shots = Column(Integer, default=0)
    shots_made = Column(Integer, default=0)
    shooting_percentage = Column(Float, nullable=True)

    # Miss pattern analysis (aggregated from shots)
    left_miss_count = Column(Integer, default=0)
    right_miss_count = Column(Integer, default=0)
    short_miss_count = Column(Integer, default=0)
    long_miss_count = Column(Integer, default=0)

    # Overall form assessment (JSON)
    form_strengths = Column(Text, nullable=True)  # JSON array
    form_weaknesses = Column(Text, nullable=True)  # JSON array
    primary_focus = Column(String(500), nullable=True)  # Single focus cue

    # Relationships
    video = relationship("Video", backref="shooting_sessions")
    shots = relationship("Shot", back_populates="session", cascade="all, delete-orphan")
    drill_recommendations = relationship(
        "DrillRecommendation", back_populates="session", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<ShootingSession(id={self.id}, shots={self.total_shots}, pct={self.shooting_percentage})>"


class Shot(Base):
    """
    Individual shot attempt with form analysis.

    Each shot has a timestamp, result, form observations, and confidence score.
    """
    __tablename__ = "shots"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("shooting_sessions.id"), nullable=False)

    # Timing
    start_time = Column(Float, nullable=False)  # seconds into video
    end_time = Column(Float, nullable=False)  # seconds into video

    # Result
    result = Column(Enum(ShotResult), default=ShotResult.UNKNOWN)
    shot_type = Column(Enum(ShotType), default=ShotType.UNKNOWN)

    # Vision analysis output
    vision_description = Column(Text, nullable=True)
    confidence = Column(Float, default=0.5)  # 0-1

    # Form analysis (individual checkpoints)
    stance_score = Column(Float, nullable=True)  # 0-1
    stance_note = Column(String(500), nullable=True)

    elbow_alignment_score = Column(Float, nullable=True)
    elbow_alignment_note = Column(String(500), nullable=True)

    release_point_score = Column(Float, nullable=True)
    release_point_note = Column(String(500), nullable=True)

    follow_through_score = Column(Float, nullable=True)
    follow_through_note = Column(String(500), nullable=True)

    balance_score = Column(Float, nullable=True)
    balance_note = Column(String(500), nullable=True)

    rhythm_score = Column(Float, nullable=True)
    rhythm_note = Column(String(500), nullable=True)

    # Overall form assessment
    overall_form_score = Column(Float, nullable=True)  # 0-1 averaged score
    coaching_cue = Column(String(100), nullable=True)  # Max 5 words, e.g., "Elbow under ball"

    # Relationships
    session = relationship("ShootingSession", back_populates="shots")

    def __repr__(self):
        return f"<Shot(id={self.id}, result={self.result}, score={self.overall_form_score})>"


class DrillRecommendation(Base):
    """
    AI-generated drill recommendation based on shooting patterns.

    Each recommendation addresses a specific issue with setup instructions.
    """
    __tablename__ = "drill_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("shooting_sessions.id"), nullable=False)

    # Drill info
    drill_name = Column(String(200), nullable=False)
    drill_description = Column(Text, nullable=False)
    setup_instructions = Column(Text, nullable=True)

    # What issue this drill addresses
    addresses_issue = Column(String(200), nullable=False)  # e.g., "elbow flare", "inconsistent release"
    form_checkpoint = Column(Enum(FormCheckpoint), nullable=True)

    # Recommendation details
    priority = Column(Integer, default=1)  # 1=highest priority
    reps_per_session = Column(Integer, default=20)
    sessions_per_week = Column(Integer, default=3)

    # Confidence that this drill will help
    confidence = Column(Float, default=0.5)

    # Relationships
    session = relationship("ShootingSession", back_populates="drill_recommendations")

    def __repr__(self):
        return f"<DrillRecommendation(id={self.id}, drill={self.drill_name}, priority={self.priority})>"
