"""
Google Docs Export Service.
Handles OAuth authentication and exporting training plans to Google Docs.
"""

import logging
from typing import Any, Optional

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.config import get_settings
from app.models.training import TrainingPlan

logger = logging.getLogger(__name__)

# Scopes required for Google Docs and Drive
SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/drive.file",
]

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class GoogleDocsExportService:
    """Service for exporting training plans to Google Docs."""

    def __init__(self):
        self.settings = get_settings()

    def get_oauth_flow(self, state: Optional[str] = None) -> Flow:
        """Create and return an OAuth flow for Google authentication."""
        client_config = {
            "web": {
                "client_id": self.settings.google_client_id,
                "client_secret": self.settings.google_client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [self.settings.google_redirect_uri],
            }
        }

        flow = Flow.from_client_config(
            client_config,
            scopes=SCOPES,
            redirect_uri=self.settings.google_redirect_uri,
        )

        if state:
            flow.state = state

        return flow

    def get_authorization_url(self, plan_id: int) -> tuple[str, str]:
        """
        Generate the Google OAuth authorization URL.
        Returns (authorization_url, state).
        """
        flow = self.get_oauth_flow()
        authorization_url, state = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
            state=str(plan_id),
        )
        return authorization_url, state

    def exchange_code_for_credentials(self, code: str, state: str) -> Credentials:
        """Exchange the authorization code for credentials."""
        flow = self.get_oauth_flow(state=state)
        flow.fetch_token(code=code)
        return flow.credentials

    def create_training_plan_document(
        self, credentials: Credentials, plan: TrainingPlan, profile_name: str
    ) -> dict[str, Any]:
        """
        Create a Google Doc with the training plan content.
        Returns document info including URL.
        """
        # Build the services
        docs_service = build("docs", "v1", credentials=credentials)
        drive_service = build("drive", "v3", credentials=credentials)

        # Create the document
        document_title = f"Training Plan - {profile_name} - Week of {plan.week_start}"
        document = docs_service.documents().create(body={"title": document_title}).execute()
        document_id = document.get("documentId")

        # Build the content requests
        requests = self._build_document_content(plan, profile_name)

        # Update the document with content
        if requests:
            docs_service.documents().batchUpdate(
                documentId=document_id,
                body={"requests": requests},
            ).execute()

        # Get the document URL
        doc_url = f"https://docs.google.com/document/d/{document_id}/edit"

        return {
            "document_id": document_id,
            "document_url": doc_url,
            "title": document_title,
        }

    def _build_document_content(
        self, plan: TrainingPlan, profile_name: str
    ) -> list[dict[str, Any]]:
        """Build the document content as a list of requests for batchUpdate."""
        requests = []
        current_index = 1

        # Helper to add text
        def add_text(text: str, bold: bool = False, font_size: int = 11) -> int:
            nonlocal current_index
            requests.append({
                "insertText": {
                    "location": {"index": current_index},
                    "text": text,
                }
            })
            text_len = len(text)

            # Apply formatting
            formatting = {"fontSize": {"magnitude": font_size, "unit": "PT"}}
            if bold:
                formatting["bold"] = True

            requests.append({
                "updateTextStyle": {
                    "range": {
                        "startIndex": current_index,
                        "endIndex": current_index + text_len,
                    },
                    "textStyle": formatting,
                    "fields": "fontSize,bold",
                }
            })
            current_index += text_len
            return text_len

        def add_heading(text: str, level: int = 1) -> int:
            nonlocal current_index
            font_sizes = {1: 24, 2: 18, 3: 14}
            size = font_sizes.get(level, 14)
            add_text(text + "\n", bold=True, font_size=size)
            return len(text) + 1

        def add_paragraph(text: str) -> int:
            return add_text(text + "\n")

        def add_newline() -> int:
            return add_text("\n")

        # Title
        add_heading(f"Training Plan: {plan.name}", level=1)
        add_paragraph(f"Player: {profile_name}")
        add_paragraph(f"Week: {plan.week_start} to {plan.week_end}")

        if plan.focus_theme:
            add_paragraph(f"Focus: {plan.focus_theme}")

        add_paragraph(f"Total Duration: {plan.total_duration_minutes} minutes")
        add_newline()

        # Game Film Insights
        if plan.game_film_insights and len(plan.game_film_insights) > 0:
            add_heading("Game Film Insights", level=2)
            for insight in plan.game_film_insights:
                add_paragraph(f"  - {insight}")
            add_newline()

        # Training Days
        add_heading("Weekly Schedule", level=2)
        add_newline()

        for day in sorted(plan.training_days, key=lambda d: d.day_of_week):
            day_name = DAY_NAMES[day.day_of_week]
            date_str = str(day.date)

            if day.is_rest_day:
                add_heading(f"{day_name} ({date_str}) - Rest Day", level=3)
                add_paragraph("Take this day to recover and rest.")
                add_newline()
                continue

            status = " [COMPLETED]" if day.is_completed else ""
            add_heading(f"{day_name} ({date_str}){status}", level=3)

            if day.focus_area:
                add_paragraph(f"Focus: {day.focus_area}")
            add_paragraph(f"Duration: {day.planned_duration_minutes} minutes")
            add_newline()

            # Drills for this day
            if day.planned_drills:
                add_text("Drills:\n", bold=True)
                for pd in sorted(day.planned_drills, key=lambda x: x.order_index):
                    drill = pd.drill
                    completed = "[X]" if pd.is_completed else "[ ]"
                    add_paragraph(
                        f"  {completed} {drill.name} ({pd.planned_duration_minutes} min)"
                    )
                    add_paragraph(f"      Category: {drill.category.value}")
                    add_paragraph(f"      Difficulty: {drill.difficulty.value}")

                    if pd.planned_sets and pd.planned_reps:
                        add_paragraph(
                            f"      Sets/Reps: {pd.planned_sets} x {pd.planned_reps}"
                        )

                    if pd.reason:
                        add_paragraph(f"      Why: {pd.reason}")

                    # Instructions
                    add_paragraph(f"      Instructions: {drill.instructions}")

                    if drill.coaching_cue:
                        add_paragraph(f"      Coaching Cue: {drill.coaching_cue}")

                    add_newline()

            if day.notes:
                add_paragraph(f"Notes: {day.notes}")

            add_newline()

        # Footer
        add_paragraph("---")
        add_paragraph("Generated by AI Basketball Coach")

        return requests
