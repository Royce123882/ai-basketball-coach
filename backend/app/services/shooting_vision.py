"""
Shooting Vision Service (Option A)

AI vision service specialized for analyzing shooting form from video frames.
Uses GPT-4o to analyze shooting mechanics across form checkpoints.
"""

import base64
import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import openai
from app.config import get_settings
from app.constants import (
    MAX_FRAMES_PER_SHOT_ANALYSIS,
    SHOOTING_VISION_SYSTEM_PROMPT,
    VISION_MAX_TOKENS,
    VISION_MODEL,
)
from app.models.shooting import ShotResult, ShotType


@dataclass
class FormCheckpointResult:
    """Result for a single form checkpoint."""

    score: Optional[float] = None  # 0-1
    note: Optional[str] = None


@dataclass
class ShootingVisionResult:
    """Result from vision analysis of a shooting segment."""

    description: str
    confidence: float
    shot_detected: bool
    shot_type: ShotType
    shot_result: ShotResult

    # Form analysis by checkpoint
    stance: FormCheckpointResult = field(default_factory=FormCheckpointResult)
    elbow_alignment: FormCheckpointResult = field(default_factory=FormCheckpointResult)
    release_point: FormCheckpointResult = field(default_factory=FormCheckpointResult)
    follow_through: FormCheckpointResult = field(default_factory=FormCheckpointResult)
    balance: FormCheckpointResult = field(default_factory=FormCheckpointResult)
    rhythm: FormCheckpointResult = field(default_factory=FormCheckpointResult)

    @property
    def overall_form_score(self) -> Optional[float]:
        """Calculate average form score across all checkpoints."""
        scores = [
            self.stance.score,
            self.elbow_alignment.score,
            self.release_point.score,
            self.follow_through.score,
            self.balance.score,
            self.rhythm.score,
        ]
        valid_scores = [s for s in scores if s is not None]
        if not valid_scores:
            return None
        return sum(valid_scores) / len(valid_scores)


class ShootingVisionService:
    """
    Vision service specialized for shooting form analysis.

    Uses GPT-4o to analyze frames and extract:
    - Shot detection (was there a shot in this segment?)
    - Shot result (made/missed and direction)
    - Form analysis across 6 checkpoints
    """

    def __init__(self):
        settings = get_settings()
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.model = VISION_MODEL

    def _encode_frame(self, frame_data: bytes) -> str:
        """Encode frame to base64 for API."""
        return base64.b64encode(frame_data).decode("utf-8")

    def _build_messages(self, frames: List[bytes]) -> List[dict]:
        """Build message payload with frames for shooting analysis."""
        content = [
            {
                "type": "text",
                "text": "Analyze these consecutive frames showing a basketball shooting attempt. "
                        "Focus on the shooter's form and mechanics. Describe the shot and analyze each form checkpoint."
            }
        ]

        # Limit frames per request (use more frames for shooting than game film)
        selected_frames = frames[:MAX_FRAMES_PER_SHOT_ANALYSIS] if len(frames) > MAX_FRAMES_PER_SHOT_ANALYSIS else frames

        for i, frame in enumerate(selected_frames):
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{self._encode_frame(frame)}",
                    "detail": "high"  # Use high detail for form analysis
                }
            })

        return [
            {"role": "system", "content": SHOOTING_VISION_SYSTEM_PROMPT},
            {"role": "user", "content": content}
        ]

    def _parse_shot_type(self, shot_type_str: str) -> ShotType:
        """Parse shot type string to enum."""
        type_map = {
            "catch_and_shoot": ShotType.CATCH_AND_SHOOT,
            "pull_up": ShotType.PULL_UP,
            "free_throw": ShotType.FREE_THROW,
            "floater": ShotType.FLOATER,
            "post_shot": ShotType.POST_SHOT,
            "layup": ShotType.LAYUP,
        }
        return type_map.get(shot_type_str.lower(), ShotType.UNKNOWN)

    def _parse_shot_result(self, result_str: str) -> ShotResult:
        """Parse shot result string to enum."""
        result_map = {
            "made": ShotResult.MADE,
            "missed_left": ShotResult.MISSED_LEFT,
            "missed_right": ShotResult.MISSED_RIGHT,
            "missed_short": ShotResult.MISSED_SHORT,
            "missed_long": ShotResult.MISSED_LONG,
            "missed_unknown": ShotResult.MISSED_UNKNOWN,
        }
        return result_map.get(result_str.lower(), ShotResult.UNKNOWN)

    def _parse_form_analysis(self, form_data: Dict) -> Dict[str, FormCheckpointResult]:
        """Parse form analysis data from API response."""
        checkpoints = {}
        for checkpoint in ["stance", "elbow_alignment", "release_point", "follow_through", "balance", "rhythm"]:
            checkpoint_data = form_data.get(checkpoint, {})
            checkpoints[checkpoint] = FormCheckpointResult(
                score=checkpoint_data.get("score"),
                note=checkpoint_data.get("note")
            )
        return checkpoints

    def analyze_shot(self, frames: List[bytes]) -> ShootingVisionResult:
        """
        Analyze a sequence of frames for shooting form.

        Args:
            frames: List of JPEG-encoded frames showing a shot attempt

        Returns:
            ShootingVisionResult with form analysis
        """
        if not frames:
            return ShootingVisionResult(
                description="No frames to analyze",
                confidence=0.0,
                shot_detected=False,
                shot_type=ShotType.UNKNOWN,
                shot_result=ShotResult.UNKNOWN
            )

        try:
            messages = self._build_messages(frames)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=VISION_MAX_TOKENS,
                response_format={"type": "json_object"}
            )

            # Parse response
            result = json.loads(response.choices[0].message.content)

            # Parse form analysis
            form_data = result.get("form_analysis", {})
            form_checkpoints = self._parse_form_analysis(form_data)

            return ShootingVisionResult(
                description=result.get("description", "Unable to analyze"),
                confidence=float(result.get("confidence", 0.5)),
                shot_detected=result.get("shot_detected", False),
                shot_type=self._parse_shot_type(result.get("shot_type", "unknown")),
                shot_result=self._parse_shot_result(result.get("shot_result", "unknown")),
                stance=form_checkpoints.get("stance", FormCheckpointResult()),
                elbow_alignment=form_checkpoints.get("elbow_alignment", FormCheckpointResult()),
                release_point=form_checkpoints.get("release_point", FormCheckpointResult()),
                follow_through=form_checkpoints.get("follow_through", FormCheckpointResult()),
                balance=form_checkpoints.get("balance", FormCheckpointResult()),
                rhythm=form_checkpoints.get("rhythm", FormCheckpointResult()),
            )

        except Exception as e:
            print(f"Shooting vision analysis error: {e}")
            return ShootingVisionResult(
                description=f"Analysis failed: {str(e)}",
                confidence=0.0,
                shot_detected=False,
                shot_type=ShotType.UNKNOWN,
                shot_result=ShotResult.UNKNOWN
            )

    def analyze_multiple_shots(self, segments_frames: List[List[bytes]]) -> List[ShootingVisionResult]:
        """
        Analyze multiple shot segments.

        Args:
            segments_frames: List of frame sequences, one per potential shot

        Returns:
            List of ShootingVisionResult for each segment
        """
        results = []
        for frames in segments_frames:
            result = self.analyze_shot(frames)
            results.append(result)
        return results
