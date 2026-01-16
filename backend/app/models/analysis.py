import enum
from datetime import datetime

from app.db.database import Base
from sqlalchemy import Boolean, Column, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship


class AnalysisStatus(str, enum.Enum):
    PENDING = "pending"
    EXTRACTING_FRAMES = "extracting_frames"
    ANALYZING_VISION = "analyzing_vision"
    GENERATING_FEEDBACK = "generating_feedback"
    GENERATING_SUMMARY = "generating_summary"
    COMPLETED = "completed"
    ERROR = "error"


class PossessionType(str, enum.Enum):
    OFFENSE = "offense"
    DEFENSE = "defense"
    TRANSITION = "transition"
    DEAD_BALL = "dead_ball"


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    status = Column(Enum(AnalysisStatus), default=AnalysisStatus.PENDING)
    progress = Column(Integer, default=0)  # 0-100
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(String(1000), nullable=True)

    # Summary fields
    summary_strengths = Column(Text, nullable=True)  # JSON array of 3 strengths
    summary_improvements = Column(Text, nullable=True)  # JSON array of 3 improvements
    summary_focus = Column(Text, nullable=True)  # Single focus item

    # Relationships
    video = relationship("Video", back_populates="analyses")
    possessions = relationship("Possession", back_populates="analysis", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Analysis(id={self.id}, video_id={self.video_id}, status={self.status})>"


class Possession(Base):
    __tablename__ = "possessions"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False)
    possession_type = Column(Enum(PossessionType), default=PossessionType.OFFENSE)
    start_time = Column(Float, nullable=False)  # seconds
    end_time = Column(Float, nullable=False)  # seconds
    vision_description = Column(Text, nullable=True)
    confidence = Column(Float, default=0.5)  # 0-1

    # Relationships
    analysis = relationship("Analysis", back_populates="possessions")
    feedbacks = relationship("Feedback", back_populates="possession", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Possession(id={self.id}, type={self.possession_type}, {self.start_time}-{self.end_time}s)>"


class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    possession_id = Column(Integer, ForeignKey("possessions.id"), nullable=False)
    observation = Column(Text, nullable=False)
    reason = Column(Text, nullable=False)
    alternative = Column(Text, nullable=True)
    confidence = Column(Float, default=0.5)  # 0-1
    is_positive = Column(Boolean, default=False)
    category = Column(String(100), nullable=True)  # e.g., "spacing", "decision-making", "positioning"

    # Relationships
    possession = relationship("Possession", back_populates="feedbacks")

    def __repr__(self):
        return f"<Feedback(id={self.id}, positive={self.is_positive})>"
