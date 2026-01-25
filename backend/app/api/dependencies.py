"""
Shared FastAPI dependencies for API endpoints.
"""

from app.db.database import get_db
from app.models.training import PlayerProfile, TrainingPlan
from app.services.google_docs_export import GoogleDocsExportService
from fastapi import Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session


def get_export_service() -> GoogleDocsExportService:
    """Dependency to get the export service."""
    return GoogleDocsExportService()


class ExportablePlanContext(BaseModel):
    """Context containing a validated training plan and profile info."""

    plan: TrainingPlan
    profile_name: str

    class Config:
        arbitrary_types_allowed = True


def get_exportable_plan(
    plan_id: int,
    db: Session = Depends(get_db),
) -> ExportablePlanContext:
    """
    Dependency to fetch and validate a training plan for export.
    Validates that the plan exists and has an exportable status.
    Returns the plan and associated profile name.
    """
    plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Training plan not found")

    if plan.status.value not in ["active", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="Can only export active or completed training plans",
        )

    profile = db.query(PlayerProfile).filter(PlayerProfile.id == plan.player_id).first()
    profile_name = profile.name if profile else "Unknown Player"

    return ExportablePlanContext(plan=plan, profile_name=profile_name)


def fetch_plan_with_profile(
    db: Session,
    plan_id: int,
) -> ExportablePlanContext:
    """
    Helper function to fetch a training plan and profile.
    Used by endpoints that don't have plan_id as a path parameter (e.g., OAuth callback).
    Does not validate status since it was already validated during init.
    """
    plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Training plan not found")

    profile = db.query(PlayerProfile).filter(PlayerProfile.id == plan.player_id).first()
    profile_name = profile.name if profile else "Unknown Player"

    return ExportablePlanContext(plan=plan, profile_name=profile_name)
