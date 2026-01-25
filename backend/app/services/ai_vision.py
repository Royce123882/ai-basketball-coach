import base64
import json
import logging
from dataclasses import dataclass
from typing import List, Optional

import openai
from app.config import get_settings
from app.constants import (
    MAX_FRAMES_PER_VISION_REQUEST,
    VISION_MAX_TOKENS,
    VISION_MODEL,
    VISION_SYSTEM_PROMPT,
)

logger = logging.getLogger(__name__)

@dataclass
class VisionAnalysisResult:
    description: str
    confidence: float
    players_detected: int
    ball_visible: bool
    action_type: str  # e.g., "shot_attempt", "pass", "dribble", "defense"


class VisionService:
    def __init__(self):
        settings = get_settings()
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.model = VISION_MODEL

    def _encode_frame(self, frame_data: bytes) -> str:
        """Encode frame to base64 for API."""
        return base64.b64encode(frame_data).decode("utf-8")

    def _build_messages(self, frames: List[bytes]) -> List[dict]:
        """Build message payload with frames."""
        content = [
            {
                "type": "text",
                "text": "Analyze these consecutive frames from a basketball game. Describe what's happening in this sequence."
            }
        ]

        # Limit frames per request to manage costs
        selected_frames = frames[:MAX_FRAMES_PER_VISION_REQUEST] if len(frames) > MAX_FRAMES_PER_VISION_REQUEST else frames

        for i, frame in enumerate(selected_frames):
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{self._encode_frame(frame)}",
                    "detail": "low"  # Use low detail to reduce costs
                }
            })

        return [
            {"role": "system", "content": VISION_SYSTEM_PROMPT},
            {"role": "user", "content": content}
        ]

    def analyze_frames(self, frames: List[bytes]) -> VisionAnalysisResult:
        """
        Analyze a sequence of frames using GPT-4o Vision.
        """
        if not frames:
            return VisionAnalysisResult(
                description="No frames to analyze",
                confidence=0.0,
                players_detected=0,
                ball_visible=False,
                action_type="unknown"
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

            return VisionAnalysisResult(
                description=result.get("description", "Unable to analyze"),
                confidence=float(result.get("confidence", 0.5)),
                players_detected=int(result.get("players_detected", 0)),
                ball_visible=result.get("ball_visible", False),
                action_type=result.get("action_type", "unknown")
            )

        except Exception as e:
            logger.exception("Vision analysis error")
            return VisionAnalysisResult(
                description=f"Analysis failed: {str(e)}",
                confidence=0.0,
                players_detected=0,
                ball_visible=False,
                action_type="error"
            )

    def analyze_segment(
        self,
        frames: List[bytes],
        context: Optional[str] = None
    ) -> VisionAnalysisResult:
        """
        Analyze a video segment with optional context from previous segments.
        """
        return self.analyze_frames(frames)
