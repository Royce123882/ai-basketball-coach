import json
import logging
from dataclasses import dataclass
from typing import List, Optional

import openai
from app.config import get_settings
from app.constants import (
    DEFAULT_SUMMARY_FOCUS,
    DEFAULT_SUMMARY_IMPROVEMENTS,
    DEFAULT_SUMMARY_STRENGTHS,
    REASONING_MAX_TOKENS,
    REASONING_MODEL,
    REASONING_SYSTEM_PROMPT,
    SUMMARY_MAX_TOKENS,
    SUMMARY_SYSTEM_PROMPT,
)
from app.models.analysis import PossessionType

logger = logging.getLogger(__name__)

@dataclass
class FeedbackItem:
    observation: str
    reason: str
    alternative: Optional[str]
    confidence: float
    is_positive: bool
    category: str  # e.g., "spacing", "decision-making", "positioning", "shot_selection"


@dataclass
class ReasoningResult:
    possession_type: PossessionType
    feedbacks: List[FeedbackItem]


class ReasoningService:
    def __init__(self):
        settings = get_settings()
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.model = REASONING_MODEL

    def analyze_possession(
        self,
        vision_description: str,
        context: Optional[str] = None
    ) -> ReasoningResult:
        """
        Generate basketball coaching feedback from vision analysis.
        """
        user_prompt = f"""Analyze this basketball play and provide coaching feedback:

Play Description:
{vision_description}

{"Previous Context: " + context if context else ""}

Provide structured feedback focusing on decision-making and positioning."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": REASONING_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=REASONING_MAX_TOKENS,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)

            # Parse possession type
            possession_type_str = result.get("possession_type", "offense")
            possession_type_map = {
                "offense": PossessionType.OFFENSE,
                "defense": PossessionType.DEFENSE,
                "transition": PossessionType.TRANSITION,
                "dead_ball": PossessionType.DEAD_BALL
            }
            possession_type = possession_type_map.get(
                possession_type_str.lower(),
                PossessionType.OFFENSE
            )

            # Parse feedbacks
            feedbacks = []
            for fb in result.get("feedbacks", []):
                feedbacks.append(FeedbackItem(
                    observation=fb.get("observation", ""),
                    reason=fb.get("reason", ""),
                    alternative=fb.get("alternative"),
                    confidence=float(fb.get("confidence", 0.5)),
                    is_positive=fb.get("is_positive", False),
                    category=fb.get("category", "general")
                ))

            return ReasoningResult(
                possession_type=possession_type,
                feedbacks=feedbacks
            )

        except Exception:
            logger.exception("Reasoning analysis error")
            return ReasoningResult(
                possession_type=PossessionType.OFFENSE,
                feedbacks=[FeedbackItem(
                    observation="Unable to analyze this play",
                    reason="Analysis encountered an error",
                    alternative=None,
                    confidence=0.0,
                    is_positive=False,
                    category="error"
                )]
            )

    def generate_summary(
        self,
        all_feedbacks: List[FeedbackItem]
    ) -> dict:
        """
        Generate a summary report from all feedback items.
        Returns dict with strengths, improvements, and focus.
        """
        if not all_feedbacks:
            return {
                "strengths": ["Keep playing and recording games to get feedback!"],
                "improvements": ["Upload more footage for detailed analysis"],
                "focus": "Continue developing your game"
            }

        # Compile feedback for summary
        positive_feedbacks = [f for f in all_feedbacks if f.is_positive]
        improvement_feedbacks = [f for f in all_feedbacks if not f.is_positive]

        feedback_summary = f"""
Positive observations ({len(positive_feedbacks)}):
{chr(10).join([f"- {f.observation}: {f.reason}" for f in positive_feedbacks[:10]])}

Areas for improvement ({len(improvement_feedbacks)}):
{chr(10).join([f"- {f.observation}: {f.reason}" for f in improvement_feedbacks[:10]])}
"""

        summary_prompt = f"""Based on the analysis of a basketball game, create a summary report.

{feedback_summary}

Provide:
1. Exactly 3 things done well (strengths)
2. Exactly 3 priority areas for improvement
3. 1 specific focus area for the next game

Be concise, specific, and encouraging. Each item should be 1 sentence.

Respond in JSON format:
{{
    "strengths": ["strength 1", "strength 2", "strength 3"],
    "improvements": ["improvement 1", "improvement 2", "improvement 3"],
    "focus": "Single focus statement for next game"
}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SUMMARY_SYSTEM_PROMPT},
                    {"role": "user", "content": summary_prompt}
                ],
                max_tokens=SUMMARY_MAX_TOKENS,
                response_format={"type": "json_object"}
            )

            return json.loads(response.choices[0].message.content)

        except Exception:
            logger.exception("Summary generation error")
            return {
                "strengths": DEFAULT_SUMMARY_STRENGTHS,
                "improvements": DEFAULT_SUMMARY_IMPROVEMENTS,
                "focus": DEFAULT_SUMMARY_FOCUS
            }
