"""
Pydantic schemas for Training Planner API.
"""

from datetime import date, datetime
from typing import List, Optional

from app.models.training import (
    DrillCategory,
    DrillDifficulty,
    PlanStatus,
    Position,
    SkillLevel,
    TrainingGoal,
)
from pydantic import BaseModel, Field

# =============================================================================
# Player Profile Schemas
# =============================================================================


class PlayerProfileCreate(BaseModel):
    """Schema for creating a new player profile."""

    name: str = Field(..., min_length=1, max_length=255)
    position: Position
    skill_level: SkillLevel = SkillLevel.INTERMEDIATE
    primary_goals: List[TrainingGoal] = Field(default_factory=list)
    training_days_per_week: int = Field(default=4, ge=1, le=7)
    minutes_per_session: int = Field(default=60, ge=15, le=180)
    height_inches: Optional[int] = Field(default=None, ge=48, le=96)
    weight_lbs: Optional[int] = Field(default=None, ge=80, le=400)


class PlayerProfileUpdate(BaseModel):
    """Schema for updating a player profile."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    position: Optional[Position] = None
    skill_level: Optional[SkillLevel] = None
    primary_goals: Optional[List[TrainingGoal]] = None
    training_days_per_week: Optional[int] = Field(default=None, ge=1, le=7)
    minutes_per_session: Optional[int] = Field(default=None, ge=15, le=180)
    height_inches: Optional[int] = Field(default=None, ge=48, le=96)
    weight_lbs: Optional[int] = Field(default=None, ge=80, le=400)


class PlayerProfileResponse(BaseModel):
    """Schema for player profile response."""

    id: int
    name: str
    position: Position
    skill_level: SkillLevel
    primary_goals: List[str]
    training_days_per_week: int
    minutes_per_session: int
    height_inches: Optional[int] = None
    weight_lbs: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# =============================================================================
# Drill Schemas
# =============================================================================


class DrillResponse(BaseModel):
    """Schema for drill response."""

    id: int
    name: str
    description: str
    instructions: str
    category: DrillCategory
    difficulty: DrillDifficulty
    min_duration_minutes: int
    max_duration_minutes: int
    equipment_needed: Optional[List[str]] = None
    space_required: Optional[str] = None
    coaching_cue: Optional[str] = None
    easier_variation: Optional[str] = None
    harder_variation: Optional[str] = None
    targets_skills: Optional[List[str]] = None

    class Config:
        from_attributes = True


class DrillCreate(BaseModel):
    """Schema for creating a new drill."""

    name: str = Field(..., min_length=1, max_length=255)
    description: str
    instructions: str
    category: DrillCategory
    difficulty: DrillDifficulty = DrillDifficulty.INTERMEDIATE
    min_duration_minutes: int = Field(default=5, ge=1)
    max_duration_minutes: int = Field(default=15, ge=1)
    equipment_needed: Optional[List[str]] = None
    space_required: Optional[str] = None
    coaching_cue: Optional[str] = Field(default=None, max_length=50)
    easier_variation: Optional[str] = None
    harder_variation: Optional[str] = None
    targets_skills: Optional[List[str]] = None


# =============================================================================
# Planned Drill Schemas
# =============================================================================


class PlannedDrillResponse(BaseModel):
    """Schema for a drill within a training day."""

    id: int
    drill_id: int
    order_index: int
    planned_duration_minutes: int
    planned_sets: Optional[int] = None
    planned_reps: Optional[int] = None
    reason: Optional[str] = None
    is_completed: bool
    completed_at: Optional[datetime] = None
    actual_duration_minutes: Optional[int] = None
    difficulty_rating: Optional[int] = None
    player_notes: Optional[str] = None
    drill: DrillResponse

    class Config:
        from_attributes = True


class PlannedDrillUpdate(BaseModel):
    """Schema for updating a planned drill (marking complete, etc.)."""

    is_completed: Optional[bool] = None
    actual_duration_minutes: Optional[int] = Field(default=None, ge=0)
    actual_sets: Optional[int] = Field(default=None, ge=0)
    actual_reps: Optional[int] = Field(default=None, ge=0)
    difficulty_rating: Optional[int] = Field(default=None, ge=1, le=5)
    player_notes: Optional[str] = None


# =============================================================================
# Training Day Schemas
# =============================================================================


class TrainingDayResponse(BaseModel):
    """Schema for a single training day."""

    id: int
    day_of_week: int
    date: date
    focus_area: Optional[str] = None
    is_rest_day: bool
    is_game_day: bool
    planned_duration_minutes: int
    actual_duration_minutes: Optional[int] = None
    is_completed: bool
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None
    planned_drills: List[PlannedDrillResponse] = []

    class Config:
        from_attributes = True


class TrainingDayUpdate(BaseModel):
    """Schema for updating a training day."""

    is_completed: Optional[bool] = None
    actual_duration_minutes: Optional[int] = Field(default=None, ge=0)
    notes: Optional[str] = None
    is_game_day: Optional[bool] = None


class TrainingDayWithPlanResponse(BaseModel):
    """Schema for a training day with its parent plan info."""

    id: int
    day_of_week: int
    date: date
    focus_area: Optional[str] = None
    is_rest_day: bool
    is_game_day: bool
    planned_duration_minutes: int
    actual_duration_minutes: Optional[int] = None
    is_completed: bool
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None
    planned_drills: List[PlannedDrillResponse] = []
    plan_id: int
    plan_name: str
    plan_focus_theme: Optional[str] = None

    class Config:
        from_attributes = True


# =============================================================================
# Training Plan Schemas
# =============================================================================


class TrainingPlanCreate(BaseModel):
    """Schema for requesting a new training plan."""

    player_id: int
    week_start: date
    focus_theme: Optional[str] = None
    include_game_insights: bool = Field(
        default=True, description="Include insights from recent game film analysis"
    )


class TrainingPlanResponse(BaseModel):
    """Schema for training plan response."""

    id: int
    player_id: int
    name: str
    week_start: date
    week_end: date
    focus_theme: Optional[str] = None
    status: PlanStatus
    total_duration_minutes: int
    primary_skills: Optional[List[str]] = None
    game_film_insights: Optional[List[str]] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    training_days: List[TrainingDayResponse] = []

    class Config:
        from_attributes = True


class TrainingPlanSummary(BaseModel):
    """Lightweight summary of a training plan (for listings)."""

    id: int
    name: str
    week_start: date
    week_end: date
    focus_theme: Optional[str] = None
    status: PlanStatus
    total_duration_minutes: int
    days_completed: int
    total_days: int
    created_at: datetime

    class Config:
        from_attributes = True


class TrainingPlanStartResponse(BaseModel):
    """Response when starting plan generation."""

    id: int
    player_id: int
    status: PlanStatus
    message: str

    class Config:
        from_attributes = True


# =============================================================================
# Weekly Progress Schemas
# =============================================================================


class WeeklyProgressResponse(BaseModel):
    """Schema for weekly training progress summary."""

    plan_id: int
    week_start: date
    week_end: date
    total_planned_minutes: int
    total_actual_minutes: int
    days_completed: int
    total_training_days: int
    drills_completed: int
    total_drills: int
    completion_percentage: float
    focus_area_breakdown: dict  # category -> minutes spent
    notes: List[str]


# =============================================================================
# Filter/Query Schemas
# =============================================================================


class DrillFilter(BaseModel):
    """Schema for filtering drills."""

    category: Optional[DrillCategory] = None
    difficulty: Optional[DrillDifficulty] = None
    max_duration_minutes: Optional[int] = None
    search: Optional[str] = None
