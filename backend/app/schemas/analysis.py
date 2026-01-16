from datetime import datetime
from typing import List, Optional

from app.models.analysis import AnalysisStatus, PossessionType
from pydantic import BaseModel


class FeedbackResponse(BaseModel):
    id: int
    observation: str
    reason: str
    alternative: Optional[str] = None
    confidence: float
    is_positive: bool
    category: Optional[str] = None

    class Config:
        from_attributes = True


class PossessionResponse(BaseModel):
    id: int
    possession_type: PossessionType
    start_time: float
    end_time: float
    vision_description: Optional[str] = None
    confidence: float
    feedbacks: List[FeedbackResponse] = []

    class Config:
        from_attributes = True


class AnalysisResponse(BaseModel):
    id: int
    video_id: int
    status: AnalysisStatus
    progress: int
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    possessions: List[PossessionResponse] = []

    class Config:
        from_attributes = True


class AnalysisStartResponse(BaseModel):
    id: int
    video_id: int
    status: AnalysisStatus
    message: str

    class Config:
        from_attributes = True


class SummaryResponse(BaseModel):
    analysis_id: int
    strengths: List[str]
    improvements: List[str]
    focus: str
    total_possessions: int
    positive_feedback_count: int
    improvement_feedback_count: int

    class Config:
        from_attributes = True
