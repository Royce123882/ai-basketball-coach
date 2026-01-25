"""
Export API endpoints.
Handles exporting training plans to Google Docs.
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.database import get_db
from app.models.training import PlayerProfile, TrainingPlan
from app.services.google_docs_export import GoogleDocsExportService

logger = logging.getLogger(__name__)

router = APIRouter()
settings = get_settings()


class ExportInitResponse(BaseModel):
    """Response when initiating export."""

    authorization_url: str
    message: str


class ExportResultResponse(BaseModel):
    """Response after successful export."""

    document_id: str
    document_url: str
    title: str
    message: str


def get_export_service() -> GoogleDocsExportService:
    """Dependency to get the export service."""
    return GoogleDocsExportService()


@router.get("/google-docs/init/{plan_id}", response_model=ExportInitResponse)
async def init_google_docs_export(
    plan_id: int,
    db: Session = Depends(get_db),
    export_service: GoogleDocsExportService = Depends(get_export_service),
):
    """
    Initialize the Google Docs export process.
    Returns the OAuth authorization URL to redirect the user to.
    """
    # Check if Google API is configured
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(
            status_code=503,
            detail="Google API is not configured. Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.",
        )

    # Verify the plan exists
    plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Training plan not found")

    if plan.status.value not in ["active", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="Can only export active or completed training plans",
        )

    # Generate authorization URL
    authorization_url, state = export_service.get_authorization_url(plan_id)

    return ExportInitResponse(
        authorization_url=authorization_url,
        message="Redirect user to authorization URL to grant access",
    )


@router.get("/oauth/callback")
async def google_oauth_callback(
    code: str = Query(..., description="Authorization code from Google"),
    state: str = Query(..., description="State parameter containing plan_id"),
    error: Optional[str] = Query(None, description="Error from OAuth"),
    db: Session = Depends(get_db),
    export_service: GoogleDocsExportService = Depends(get_export_service),
):
    """
    Handle the OAuth callback from Google.
    Creates the Google Doc and redirects to it.
    """
    if error:
        logger.error(f"OAuth error: {error}")
        # Redirect to frontend with error
        frontend_url = "http://localhost:3000"
        return RedirectResponse(
            url=f"{frontend_url}/training?export_error={error}"
        )

    try:
        plan_id = int(state)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid state parameter")

    # Get the training plan
    plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Training plan not found")

    # Get player profile for the name
    profile = db.query(PlayerProfile).filter(PlayerProfile.id == plan.player_id).first()
    profile_name = profile.name if profile else "Unknown Player"

    try:
        # Exchange code for credentials
        credentials = export_service.exchange_code_for_credentials(code, state)

        # Create the document
        result = export_service.create_training_plan_document(
            credentials=credentials,
            plan=plan,
            profile_name=profile_name,
        )

        logger.info(f"Created Google Doc: {result['document_url']}")

        # Redirect to the document
        return RedirectResponse(url=result["document_url"])

    except Exception as e:
        logger.exception("Failed to create Google Doc")
        frontend_url = "http://localhost:3000"
        return RedirectResponse(
            url=f"{frontend_url}/training?export_error=Failed to create document: {str(e)}"
        )


@router.post("/google-docs/export/{plan_id}", response_model=ExportResultResponse)
async def export_to_google_docs_with_token(
    plan_id: int,
    access_token: str = Query(..., description="Google OAuth access token"),
    refresh_token: Optional[str] = Query(None, description="Google OAuth refresh token"),
    db: Session = Depends(get_db),
    export_service: GoogleDocsExportService = Depends(get_export_service),
):
    """
    Export a training plan to Google Docs using an existing access token.
    This endpoint is for cases where the frontend already has the tokens.
    """
    from google.oauth2.credentials import Credentials

    # Verify the plan exists
    plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Training plan not found")

    if plan.status.value not in ["active", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="Can only export active or completed training plans",
        )

    # Get player profile
    profile = db.query(PlayerProfile).filter(PlayerProfile.id == plan.player_id).first()
    profile_name = profile.name if profile else "Unknown Player"

    try:
        # Create credentials from tokens
        credentials = Credentials(
            token=access_token,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.google_client_id,
            client_secret=settings.google_client_secret,
        )

        # Create the document
        result = export_service.create_training_plan_document(
            credentials=credentials,
            plan=plan,
            profile_name=profile_name,
        )

        return ExportResultResponse(
            document_id=result["document_id"],
            document_url=result["document_url"],
            title=result["title"],
            message="Training plan exported successfully to Google Docs",
        )

    except Exception as e:
        logger.exception("Failed to export to Google Docs")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to export to Google Docs: {str(e)}",
        )
