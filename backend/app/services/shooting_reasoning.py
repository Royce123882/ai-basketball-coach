"""
Shooting Coach Reasoning Service (Option A)

AI reasoning service that analyzes shooting form patterns and generates:
- Form strengths and weaknesses
- Coaching cues (max 5 words)
- Drill recommendations
"""

import json
from dataclasses import dataclass
from typing import Dict, List, Optional

import openai
from app.config import get_settings
from app.constants import (
    DEFAULT_SHOOTING_FOCUS,
    DEFAULT_SHOOTING_STRENGTHS,
    DEFAULT_SHOOTING_WEAKNESSES,
    DRILL_LIBRARY,
    REASONING_MAX_TOKENS,
    REASONING_MODEL,
    SHOOTING_REASONING_SYSTEM_PROMPT,
)
from app.models.shooting import FormCheckpoint, ShotResult
from app.services.shooting_vision import ShootingVisionResult


@dataclass
class CoachingCue:
    """A short coaching cue (max 5 words) with context."""

    cue: str
    addresses: str


@dataclass
class DrillRecommendation:
    """AI-recommended drill to address a form issue."""

    drill_name: str
    description: str
    setup_instructions: str
    addresses_issue: str
    form_checkpoint: Optional[FormCheckpoint]
    priority: int  # 1=highest
    reps_per_session: int
    sessions_per_week: int
    confidence: float


@dataclass
class ShootingCoachResult:
    """Complete coaching analysis result."""

    form_strengths: List[str]
    form_weaknesses: List[str]
    primary_focus: str
    coaching_cues: List[CoachingCue]
    drill_recommendations: List[DrillRecommendation]


class ShootingCoachService:
    """
    Reasoning service that generates coaching feedback from shooting analysis.

    Takes vision analysis results and generates:
    - Pattern analysis (miss tendencies, form consistency)
    - Coaching cues (short, actionable)
    - Drill recommendations (from library or custom)
    """

    def __init__(self):
        settings = get_settings()
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.model = REASONING_MODEL

    def _compile_shot_summary(self, vision_results: List[ShootingVisionResult]) -> str:
        """Compile vision results into a summary for the reasoning model."""
        if not vision_results:
            return "No shots analyzed."

        # Count results
        shots_detected = [r for r in vision_results if r.shot_detected]
        total_shots = len(shots_detected)

        if total_shots == 0:
            return "No shots detected in the video."

        # Count makes/misses
        makes = sum(1 for r in shots_detected if r.shot_result == ShotResult.MADE)
        misses = total_shots - makes

        # Count miss directions
        miss_left = sum(1 for r in shots_detected if r.shot_result == ShotResult.MISSED_LEFT)
        miss_right = sum(1 for r in shots_detected if r.shot_result == ShotResult.MISSED_RIGHT)
        miss_short = sum(1 for r in shots_detected if r.shot_result == ShotResult.MISSED_SHORT)
        miss_long = sum(1 for r in shots_detected if r.shot_result == ShotResult.MISSED_LONG)

        # Average form scores
        form_averages = self._calculate_form_averages(shots_detected)

        # Build summary
        summary = f"""Shooting Session Summary:
- Total shots: {total_shots}
- Made: {makes} ({100*makes//total_shots}%)
- Missed: {misses}

Miss Pattern Analysis:
- Left: {miss_left}
- Right: {miss_right}
- Short: {miss_short}
- Long: {miss_long}

Average Form Scores (0-1 scale):
- Stance: {form_averages.get('stance', 'N/A')}
- Elbow Alignment: {form_averages.get('elbow_alignment', 'N/A')}
- Release Point: {form_averages.get('release_point', 'N/A')}
- Follow Through: {form_averages.get('follow_through', 'N/A')}
- Balance: {form_averages.get('balance', 'N/A')}
- Rhythm: {form_averages.get('rhythm', 'N/A')}

Individual Shot Notes:
"""
        # Add top form notes
        for i, result in enumerate(shots_detected[:5]):  # Limit to first 5 shots
            summary += f"\nShot {i+1}: {result.description[:200]}..."
            if result.stance.note:
                summary += f"\n  - Stance: {result.stance.note}"
            if result.elbow_alignment.note:
                summary += f"\n  - Elbow: {result.elbow_alignment.note}"
            if result.follow_through.note:
                summary += f"\n  - Follow-through: {result.follow_through.note}"

        return summary

    def _calculate_form_averages(self, vision_results: List[ShootingVisionResult]) -> Dict[str, str]:
        """Calculate average form scores across all shots."""
        averages = {}

        for checkpoint in ["stance", "elbow_alignment", "release_point", "follow_through", "balance", "rhythm"]:
            scores = []
            for result in vision_results:
                checkpoint_result = getattr(result, checkpoint, None)
                if checkpoint_result and checkpoint_result.score is not None:
                    scores.append(checkpoint_result.score)

            if scores:
                avg = sum(scores) / len(scores)
                averages[checkpoint] = f"{avg:.2f}"
            else:
                averages[checkpoint] = "N/A"

        return averages

    def _parse_form_checkpoint(self, checkpoint_str: str) -> Optional[FormCheckpoint]:
        """Parse form checkpoint string to enum."""
        checkpoint_map = {
            "stance": FormCheckpoint.STANCE,
            "elbow_alignment": FormCheckpoint.ELBOW_ALIGNMENT,
            "release_point": FormCheckpoint.RELEASE_POINT,
            "follow_through": FormCheckpoint.FOLLOW_THROUGH,
            "balance": FormCheckpoint.BALANCE,
            "rhythm": FormCheckpoint.RHYTHM,
        }
        return checkpoint_map.get(checkpoint_str.lower())

    def analyze_session(self, vision_results: List[ShootingVisionResult]) -> ShootingCoachResult:
        """
        Generate coaching feedback from vision analysis results.

        Args:
            vision_results: List of ShootingVisionResult from vision analysis

        Returns:
            ShootingCoachResult with strengths, weaknesses, cues, and drills
        """
        if not vision_results:
            return ShootingCoachResult(
                form_strengths=DEFAULT_SHOOTING_STRENGTHS,
                form_weaknesses=DEFAULT_SHOOTING_WEAKNESSES,
                primary_focus=DEFAULT_SHOOTING_FOCUS,
                coaching_cues=[],
                drill_recommendations=[]
            )

        # Compile summary for reasoning
        summary = self._compile_shot_summary(vision_results)

        user_prompt = f"""Analyze this shooting session and provide coaching feedback:

{summary}

Based on the form analysis and miss patterns, provide:
1. 3 form strengths (things done well)
2. 2-3 form weaknesses (areas to improve)
3. 1 primary focus for next practice
4. 2-3 short coaching cues (max 5 words each)
5. 2-3 specific drill recommendations

Be specific and actionable. Focus on the most impactful improvements."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SHOOTING_REASONING_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=REASONING_MAX_TOKENS,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)

            # Parse coaching cues
            coaching_cues = []
            for cue_data in result.get("coaching_cues", []):
                coaching_cues.append(CoachingCue(
                    cue=cue_data.get("cue", "")[:50],  # Enforce max length
                    addresses=cue_data.get("addresses", "")
                ))

            # Parse drill recommendations
            drill_recommendations = []
            for drill_data in result.get("drill_recommendations", []):
                drill_recommendations.append(DrillRecommendation(
                    drill_name=drill_data.get("drill_name", "Custom Drill"),
                    description=drill_data.get("description", ""),
                    setup_instructions=drill_data.get("setup_instructions", ""),
                    addresses_issue=drill_data.get("addresses_issue", ""),
                    form_checkpoint=self._parse_form_checkpoint(
                        drill_data.get("form_checkpoint", "")
                    ),
                    priority=drill_data.get("priority", 1),
                    reps_per_session=drill_data.get("reps_per_session", 20),
                    sessions_per_week=drill_data.get("sessions_per_week", 3),
                    confidence=0.7  # Default confidence for AI-generated drills
                ))

            return ShootingCoachResult(
                form_strengths=result.get("form_strengths", DEFAULT_SHOOTING_STRENGTHS),
                form_weaknesses=result.get("form_weaknesses", DEFAULT_SHOOTING_WEAKNESSES),
                primary_focus=result.get("primary_focus", DEFAULT_SHOOTING_FOCUS),
                coaching_cues=coaching_cues,
                drill_recommendations=drill_recommendations
            )

        except Exception as e:
            print(f"Shooting coach reasoning error: {e}")
            return ShootingCoachResult(
                form_strengths=DEFAULT_SHOOTING_STRENGTHS,
                form_weaknesses=DEFAULT_SHOOTING_WEAKNESSES,
                primary_focus=DEFAULT_SHOOTING_FOCUS,
                coaching_cues=[],
                drill_recommendations=[]
            )

    def get_library_drill(self, drill_key: str) -> Optional[DrillRecommendation]:
        """Get a drill from the built-in library."""
        drill_data = DRILL_LIBRARY.get(drill_key)
        if not drill_data:
            return None

        # Parse checkpoints
        checkpoints = drill_data.get("checkpoints", [])
        primary_checkpoint = None
        if checkpoints:
            primary_checkpoint = self._parse_form_checkpoint(checkpoints[0])

        return DrillRecommendation(
            drill_name=drill_data.get("name", drill_key),
            description=drill_data.get("description", ""),
            setup_instructions=drill_data.get("setup", ""),
            addresses_issue=", ".join(checkpoints),
            form_checkpoint=primary_checkpoint,
            priority=1,
            reps_per_session=drill_data.get("reps", 20),
            sessions_per_week=3,
            confidence=0.9  # High confidence for library drills
        )

    def recommend_drills_for_weakness(self, weakness: str) -> List[DrillRecommendation]:
        """Recommend drills from the library based on identified weakness."""
        recommendations = []

        # Map weaknesses to relevant drills
        weakness_lower = weakness.lower()

        if "elbow" in weakness_lower or "alignment" in weakness_lower:
            drill = self.get_library_drill("elbow_wall_check")
            if drill:
                recommendations.append(drill)
            drill = self.get_library_drill("one_hand_form")
            if drill:
                drill.priority = 2
                recommendations.append(drill)

        if "follow" in weakness_lower or "through" in weakness_lower:
            drill = self.get_library_drill("follow_through_hold")
            if drill:
                recommendations.append(drill)

        if "release" in weakness_lower:
            drill = self.get_library_drill("wall_release")
            if drill:
                recommendations.append(drill)

        if "balance" in weakness_lower or "stance" in weakness_lower:
            drill = self.get_library_drill("balance_beam")
            if drill:
                recommendations.append(drill)

        if "rhythm" in weakness_lower or "timing" in weakness_lower:
            drill = self.get_library_drill("rhythm_dribble")
            if drill:
                recommendations.append(drill)

        # Always recommend form shooting as foundational
        if not recommendations:
            drill = self.get_library_drill("form_shooting")
            if drill:
                recommendations.append(drill)

        return recommendations

    def generate_shot_cue(self, vision_result: ShootingVisionResult) -> Optional[str]:
        """Generate a quick coaching cue for a single shot."""
        # Find the lowest-scoring checkpoint
        checkpoints = {
            "stance": vision_result.stance.score,
            "elbow": vision_result.elbow_alignment.score,
            "release": vision_result.release_point.score,
            "follow_through": vision_result.follow_through.score,
            "balance": vision_result.balance.score,
            "rhythm": vision_result.rhythm.score,
        }

        # Filter out None values
        valid_checkpoints = {k: v for k, v in checkpoints.items() if v is not None}

        if not valid_checkpoints:
            return None

        # Find lowest score
        lowest_checkpoint = min(valid_checkpoints, key=valid_checkpoints.get)

        # Generate cue based on weakest checkpoint
        cue_map = {
            "stance": "Feet shoulder width apart",
            "elbow": "Elbow under ball",
            "release": "Release high, aim up",
            "follow_through": "Snap wrist, hold finish",
            "balance": "Stay balanced, land soft",
            "rhythm": "Smooth one motion shot",
        }

        return cue_map.get(lowest_checkpoint)
