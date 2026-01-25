"""
Google Docs Export Service.
Handles OAuth authentication and exporting training plans to Google Docs.
"""

import logging
from typing import Any, Optional

from app.config import get_settings
from app.constants import (
    DAY_NAMES,
    GOOGLE_DOCS_CATEGORY_COLORS,
    GOOGLE_DOCS_COLORS,
    GOOGLE_DOCS_SCOPES,
    GOOGLE_DRIVE_EXPORT_FOLDER,
)
from app.models.training import TrainingPlan
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)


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
            scopes=GOOGLE_DOCS_SCOPES,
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

    def _get_or_create_export_folder(self, drive_service) -> str:
        """
        Find or create the export folder in Google Drive.
        Returns the folder ID.
        """
        # Search for existing folder
        query = (
            f"name = '{GOOGLE_DRIVE_EXPORT_FOLDER}' "
            "and mimeType = 'application/vnd.google-apps.folder' "
            "and trashed = false"
        )
        results = drive_service.files().list(
            q=query,
            spaces="drive",
            fields="files(id, name)",
            pageSize=1,
        ).execute()

        files = results.get("files", [])

        if files:
            folder_id = files[0]["id"]
            logger.info(f"Found existing export folder: {folder_id}")
            return folder_id

        # Create the folder
        folder_metadata = {
            "name": GOOGLE_DRIVE_EXPORT_FOLDER,
            "mimeType": "application/vnd.google-apps.folder",
        }
        folder = drive_service.files().create(
            body=folder_metadata,
            fields="id",
        ).execute()

        folder_id = folder.get("id")
        logger.info(f"Created new export folder: {folder_id}")
        return folder_id

    def create_training_plan_document(
        self, credentials: Credentials, plan: TrainingPlan, profile_name: str
    ) -> dict[str, Any]:
        """
        Create a Google Doc with the training plan content.
        The document is saved in the "AI Basketball Coach Training Plan" folder.
        Returns document info including URL.
        """
        # Build the services
        docs_service = build("docs", "v1", credentials=credentials)
        drive_service = build("drive", "v3", credentials=credentials)

        # Get or create the export folder
        folder_id = self._get_or_create_export_folder(drive_service)

        # Create the document
        document_title = f"Training Plan - {profile_name} - Week of {plan.week_start}"
        document = docs_service.documents().create(body={"title": document_title}).execute()
        document_id = document.get("documentId")

        # Move the document to the export folder
        # First, get the current parent(s)
        file = drive_service.files().get(
            fileId=document_id,
            fields="parents",
        ).execute()
        previous_parents = ",".join(file.get("parents", []))

        # Move to the export folder
        drive_service.files().update(
            fileId=document_id,
            addParents=folder_id,
            removeParents=previous_parents,
            fields="id, parents",
        ).execute()

        logger.info(f"Moved document {document_id} to folder {folder_id}")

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

        def add_text(
            text: str,
            bold: bool = False,
            italic: bool = False,
            font_size: int = 11,
            color: dict = None,
        ) -> int:
            nonlocal current_index
            requests.append({
                "insertText": {
                    "location": {"index": current_index},
                    "text": text,
                }
            })
            text_len = len(text)

            # Build formatting
            formatting = {"fontSize": {"magnitude": font_size, "unit": "PT"}}
            fields = ["fontSize"]

            if bold:
                formatting["bold"] = True
                fields.append("bold")
            if italic:
                formatting["italic"] = True
                fields.append("italic")
            if color:
                formatting["foregroundColor"] = {"color": {"rgbColor": color}}
                fields.append("foregroundColor")

            requests.append({
                "updateTextStyle": {
                    "range": {
                        "startIndex": current_index,
                        "endIndex": current_index + text_len,
                    },
                    "textStyle": formatting,
                    "fields": ",".join(fields),
                }
            })
            current_index += text_len
            return text_len

        def add_heading(text: str, level: int = 1, color: dict = None) -> int:
            config = {
                1: {"size": 28, "color": GOOGLE_DOCS_COLORS["orange"]},
                2: {"size": 20, "color": GOOGLE_DOCS_COLORS["blue"]},
                3: {"size": 14, "color": GOOGLE_DOCS_COLORS["dark"]},
            }
            cfg = config.get(level, config[3])
            use_color = color or cfg["color"]
            add_text(text + "\n", bold=True, font_size=cfg["size"], color=use_color)
            return len(text) + 1

        def add_paragraph(text: str, color: dict = None, italic: bool = False) -> int:
            return add_text(text + "\n", color=color, italic=italic)

        def add_newline() -> int:
            return add_text("\n")

        def add_divider() -> None:
            add_text("━" * 50 + "\n", color=GOOGLE_DOCS_COLORS["light_gray"], font_size=8)

        def add_label_value(label: str, value: str, label_color: dict = None) -> None:
            add_text(f"{label}: ", bold=True, color=label_color or GOOGLE_DOCS_COLORS["gray"])
            add_text(f"{value}\n", color=GOOGLE_DOCS_COLORS["dark"])

        def add_bullet_list(items: list[str], color: dict = None) -> None:
            nonlocal current_index
            if not items:
                return

            start_index = current_index
            for item in items:
                add_text(item + "\n", color=color)
            end_index = current_index

            requests.append({
                "createParagraphBullets": {
                    "range": {
                        "startIndex": start_index,
                        "endIndex": end_index - 1,
                    },
                    "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE",
                }
            })

        # ═══════════════════════════════════════════════════════════════
        # HEADER SECTION
        # ═══════════════════════════════════════════════════════════════

        add_heading(f"{plan.name}", level=1)
        add_divider()
        add_newline()

        # Plan overview
        add_text("PLAN OVERVIEW\n", bold=True, font_size=12, color=GOOGLE_DOCS_COLORS["blue"])
        add_label_value("Player", profile_name)
        add_label_value("Week", f"{plan.week_start} to {plan.week_end}")
        if plan.focus_theme:
            add_label_value("Focus", plan.focus_theme, GOOGLE_DOCS_COLORS["orange"])
        add_label_value("Total Duration", f"{plan.total_duration_minutes} minutes")
        add_newline()

        # ═══════════════════════════════════════════════════════════════
        # GAME FILM INSIGHTS
        # ═══════════════════════════════════════════════════════════════

        if plan.game_film_insights and len(plan.game_film_insights) > 0:
            add_divider()
            add_heading("Game Film Insights", level=2)
            add_paragraph(
                "Key observations from your recent game footage:",
                color=GOOGLE_DOCS_COLORS["gray"],
                italic=True,
            )
            add_newline()
            add_bullet_list(plan.game_film_insights, color=GOOGLE_DOCS_COLORS["dark"])
            add_newline()

        # ═══════════════════════════════════════════════════════════════
        # WEEKLY SCHEDULE
        # ═══════════════════════════════════════════════════════════════

        add_divider()
        add_heading("Weekly Schedule", level=2)
        add_newline()

        for day in sorted(plan.training_days, key=lambda d: d.day_of_week):
            day_name = DAY_NAMES[day.day_of_week]
            date_str = str(day.date)

            # Rest day styling
            if day.is_rest_day:
                add_text(
                    f"{day_name} ({date_str}) - REST DAY\n",
                    bold=True,
                    font_size=14,
                    color=GOOGLE_DOCS_COLORS["rest_purple"],
                )
                add_paragraph(
                    "Take this day to recover. Stay hydrated and get good sleep!",
                    color=GOOGLE_DOCS_COLORS["gray"],
                    italic=True,
                )
                add_newline()
                continue

            # Training day header
            status_text = " - COMPLETED" if day.is_completed else ""
            header_color = GOOGLE_DOCS_COLORS["green"] if day.is_completed else GOOGLE_DOCS_COLORS["dark"]
            add_text(f"{day_name} ({date_str}){status_text}\n", bold=True, font_size=14, color=header_color)

            # Day details
            if day.focus_area:
                add_text("Focus: ", bold=True, font_size=10, color=GOOGLE_DOCS_COLORS["gray"])
                add_text(f"{day.focus_area}\n", font_size=10, color=GOOGLE_DOCS_COLORS["orange"])
            add_text("Duration: ", bold=True, font_size=10, color=GOOGLE_DOCS_COLORS["gray"])
            add_text(f"{day.planned_duration_minutes} minutes\n", font_size=10)
            add_newline()

            # Drills section
            if day.planned_drills:
                for pd in sorted(day.planned_drills, key=lambda x: x.order_index):
                    drill = pd.drill
                    category_key = drill.category.value.lower().replace(" ", "_")
                    drill_color = GOOGLE_DOCS_CATEGORY_COLORS.get(category_key, GOOGLE_DOCS_COLORS["blue"])

                    # Drill header with status
                    status_icon = "[x]" if pd.is_completed else "[ ]"
                    status_color = GOOGLE_DOCS_COLORS["green"] if pd.is_completed else GOOGLE_DOCS_COLORS["gray"]
                    add_text(f"  {status_icon} ", font_size=11, color=status_color)
                    add_text(f"{drill.name}", bold=True, font_size=11, color=drill_color)
                    add_text(f"  |  {pd.planned_duration_minutes} min", font_size=10, color=GOOGLE_DOCS_COLORS["gray"])
                    add_text(f"  |  {drill.category.value}", font_size=10, italic=True, color=drill_color)
                    add_text(f"  |  {drill.difficulty.value}\n", font_size=10, color=GOOGLE_DOCS_COLORS["gray"])

                    # Sets/Reps if applicable
                    if pd.planned_sets and pd.planned_reps:
                        add_text(f"      Sets/Reps: {pd.planned_sets} x {pd.planned_reps}\n", font_size=10, color=GOOGLE_DOCS_COLORS["dark"])

                    # Why this drill
                    if pd.reason:
                        add_text("      Why: ", font_size=10, bold=True, color=GOOGLE_DOCS_COLORS["gray"])
                        add_text(f"{pd.reason}\n", font_size=10, italic=True, color=GOOGLE_DOCS_COLORS["gray"])

                    # Instructions
                    add_text("      Instructions: ", font_size=10, bold=True, color=GOOGLE_DOCS_COLORS["gray"])
                    add_text(f"{drill.instructions}\n", font_size=10, color=GOOGLE_DOCS_COLORS["dark"])

                    # Coaching cue
                    if drill.coaching_cue:
                        add_text("      Coaching Cue: ", font_size=10, bold=True, color=GOOGLE_DOCS_COLORS["blue"])
                        add_text(f'"{drill.coaching_cue}"\n', font_size=10, italic=True, color=GOOGLE_DOCS_COLORS["blue"])

                    add_newline()

            # Day notes
            if day.notes:
                add_text("Notes: ", bold=True, font_size=10, color=GOOGLE_DOCS_COLORS["gray"])
                add_text(f"{day.notes}\n", font_size=10, italic=True)

            add_newline()

        # ═══════════════════════════════════════════════════════════════
        # FOOTER
        # ═══════════════════════════════════════════════════════════════

        add_divider()
        add_newline()
        add_text(
            "Generated by AI Basketball Coach\n",
            italic=True,
            font_size=10,
            color=GOOGLE_DOCS_COLORS["light_gray"],
        )
        add_text(
            "Train hard. Stay focused. Get better every day.\n",
            italic=True,
            font_size=10,
            color=GOOGLE_DOCS_COLORS["orange"],
        )

        return requests
