"""
Training Planner Service for generating personalized weekly training plans.
Uses AI to create structured plans based on player profile and game insights.
"""

import json
from dataclasses import dataclass
from datetime import date, timedelta
from typing import List, Optional

import openai
from app.config import get_settings
from app.constants import (
    POSITION_FOCUS_AREAS,
    REASONING_MODEL,
    SKILL_LEVEL_INTENSITY,
    TRAINING_ADAPTATION_PROMPT,
    TRAINING_PLAN_MAX_TOKENS,
    TRAINING_PLAN_SYSTEM_PROMPT,
)
from app.models.training import (
    Drill,
    DrillCategory,
    PlayerProfile,
    Position,
    SkillLevel,
    TrainingGoal,
)
from sqlalchemy.orm import Session


@dataclass
class PlannedDrillSpec:
    """Specification for a drill within a training day."""

    drill_name: str
    duration_minutes: int
    sets: Optional[int]
    reps: Optional[int]
    reason: str


@dataclass
class TrainingDaySpec:
    """Specification for a single training day."""

    day_of_week: int  # 0=Monday
    focus_area: str
    is_rest_day: bool
    planned_duration_minutes: int
    drills: List[PlannedDrillSpec]


@dataclass
class TrainingPlanSpec:
    """Complete training plan specification from AI."""

    plan_name: str
    focus_theme: str
    training_days: List[TrainingDaySpec]
    weekly_notes: str


class TrainingPlannerService:
    """Service for generating AI-powered training plans."""

    def __init__(self):
        settings = get_settings()
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.model = REASONING_MODEL

    def generate_plan(
        self,
        profile: PlayerProfile,
        week_start: date,
        available_drills: List[Drill],
        game_insights: Optional[List[str]] = None,
        custom_focus: Optional[str] = None,
    ) -> TrainingPlanSpec:
        """
        Generate a personalized weekly training plan.

        Args:
            profile: Player profile with position, skill level, goals
            week_start: Start date of the training week
            available_drills: List of drills in the library
            game_insights: Optional insights from game film analysis
            custom_focus: Optional custom focus theme override

        Returns:
            TrainingPlanSpec with complete plan details
        """
        # Build context about the player
        player_context = self._build_player_context(profile)

        # Build drill library summary
        drill_summary = self._build_drill_summary(available_drills, profile)

        # Build game insights context if available
        insights_context = ""
        if game_insights:
            insights_context = TRAINING_ADAPTATION_PROMPT.format(
                insights="\n".join([f"- {insight}" for insight in game_insights])
            )

        # Calculate training days
        training_days = self._get_training_days(week_start, profile.training_days_per_week)

        user_prompt = f"""Create a weekly training plan for the following player:

{player_context}

Training Schedule:
- Week Start: {week_start.strftime('%A, %B %d, %Y')}
- Training Days: {', '.join([d.strftime('%A') for d in training_days])}
- Session Duration: {profile.minutes_per_session} minutes per session

{insights_context}

{f'Focus Theme Override: {custom_focus}' if custom_focus else ''}

Available Drills:
{drill_summary}

Create a detailed weekly plan that:
1. Addresses the player's goals and position requirements
2. Includes variety while building on fundamentals
3. Progressively increases intensity through the week
4. Balances skill work with conditioning
5. Provides clear reasoning for each drill selection

Important: Only use drills from the available drills list. Match drill names exactly."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": TRAINING_PLAN_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=TRAINING_PLAN_MAX_TOKENS,
                response_format={"type": "json_object"},
            )

            result = json.loads(response.choices[0].message.content)
            return self._parse_plan_response(result, training_days)

        except Exception as e:
            print(f"Training plan generation error: {e}")
            # Return a basic fallback plan
            return self._generate_fallback_plan(profile, training_days, available_drills)

    def _build_player_context(self, profile: PlayerProfile) -> str:
        """Build a description of the player for the AI prompt."""
        # Parse goals
        goals = []
        if profile.primary_goals:
            try:
                goals = json.loads(profile.primary_goals)
            except (json.JSONDecodeError, TypeError):
                goals = []

        # Get position-specific focus areas
        position_focus = POSITION_FOCUS_AREAS.get(profile.position.value, [])

        # Get intensity multiplier
        intensity = SKILL_LEVEL_INTENSITY.get(profile.skill_level.value, 1.0)

        context = f"""Player Profile:
- Name: {profile.name}
- Position: {profile.position.value.replace('_', ' ').title()}
- Skill Level: {profile.skill_level.value.title()}
- Training Intensity Factor: {intensity:.0%}

Training Preferences:
- Days per week: {profile.training_days_per_week}
- Minutes per session: {profile.minutes_per_session}

Primary Goals:
{chr(10).join([f'- {g.replace("_", " ").title()}' for g in goals]) if goals else '- General improvement'}

Position-Specific Focus Areas:
{chr(10).join([f'- {area.replace("_", " ").title()}' for area in position_focus])}"""

        if profile.height_inches or profile.weight_lbs:
            context += "\n\nPhysical Attributes:"
            if profile.height_inches:
                feet = profile.height_inches // 12
                inches = profile.height_inches % 12
                context += f"\n- Height: {feet}'{inches}\""
            if profile.weight_lbs:
                context += f"\n- Weight: {profile.weight_lbs} lbs"

        return context

    def _build_drill_summary(
        self, drills: List[Drill], profile: PlayerProfile
    ) -> str:
        """Build a summary of available drills for the AI prompt."""
        # Group drills by category
        categorized: dict[str, List[str]] = {}
        for drill in drills:
            if not drill.is_active:
                continue

            # Filter by skill level appropriateness
            if self._is_drill_appropriate(drill, profile):
                category = drill.category.value
                if category not in categorized:
                    categorized[category] = []
                categorized[category].append(
                    f"  - {drill.name} ({drill.min_duration_minutes}-{drill.max_duration_minutes} min, "
                    f"{drill.difficulty.value})"
                )

        summary_parts = []
        for category, drill_list in categorized.items():
            category_name = category.replace("_", " ").title()
            summary_parts.append(f"{category_name}:\n" + "\n".join(drill_list))

        return "\n\n".join(summary_parts)

    def _is_drill_appropriate(self, drill: Drill, profile: PlayerProfile) -> bool:
        """Check if a drill is appropriate for the player's skill level."""
        skill_order = ["beginner", "intermediate", "advanced"]

        player_level = profile.skill_level.value
        drill_level = drill.difficulty.value

        # Allow drills at or below player's level, plus one level above for challenge
        player_idx = skill_order.index(player_level) if player_level in skill_order else 1
        drill_idx = skill_order.index(drill_level) if drill_level in skill_order else 1

        return drill_idx <= player_idx + 1

    def _get_training_days(self, week_start: date, days_per_week: int) -> List[date]:
        """
        Determine which days of the week to train.
        Distributes training days evenly throughout the week.
        """
        if days_per_week >= 7:
            return [week_start + timedelta(days=i) for i in range(7)]

        # Common patterns based on days per week
        day_patterns = {
            1: [0],  # Monday
            2: [0, 3],  # Monday, Thursday
            3: [0, 2, 4],  # Monday, Wednesday, Friday
            4: [0, 1, 3, 4],  # Monday, Tuesday, Thursday, Friday
            5: [0, 1, 2, 3, 4],  # Monday-Friday
            6: [0, 1, 2, 3, 4, 5],  # Monday-Saturday
        }

        pattern = day_patterns.get(days_per_week, [0, 2, 4])
        return [week_start + timedelta(days=d) for d in pattern]

    def _parse_plan_response(
        self, result: dict, training_dates: List[date]
    ) -> TrainingPlanSpec:
        """Parse the AI response into a TrainingPlanSpec."""
        training_days = []

        for day_data in result.get("training_days", []):
            drills = []
            for drill_data in day_data.get("drills", []):
                drills.append(
                    PlannedDrillSpec(
                        drill_name=drill_data.get("drill_name", ""),
                        duration_minutes=drill_data.get("duration_minutes", 10),
                        sets=drill_data.get("sets"),
                        reps=drill_data.get("reps"),
                        reason=drill_data.get("reason", ""),
                    )
                )

            training_days.append(
                TrainingDaySpec(
                    day_of_week=day_data.get("day_of_week", 0),
                    focus_area=day_data.get("focus_area", "General Training"),
                    is_rest_day=day_data.get("is_rest_day", False),
                    planned_duration_minutes=day_data.get("planned_duration_minutes", 60),
                    drills=drills,
                )
            )

        return TrainingPlanSpec(
            plan_name=result.get("plan_name", "Weekly Training Plan"),
            focus_theme=result.get("focus_theme", "General Development"),
            training_days=training_days,
            weekly_notes=result.get("weekly_notes", ""),
        )

    def _generate_fallback_plan(
        self,
        profile: PlayerProfile,
        training_dates: List[date],
        available_drills: List[Drill],
    ) -> TrainingPlanSpec:
        """Generate a basic fallback plan if AI generation fails."""
        # Get position-specific focus areas
        position_focus = POSITION_FOCUS_AREAS.get(
            profile.position.value, ["ball_handling", "shooting", "defense"]
        )

        # Group drills by category
        drills_by_category: dict[str, List[Drill]] = {}
        for drill in available_drills:
            if drill.is_active and self._is_drill_appropriate(drill, profile):
                cat = drill.category.value
                if cat not in drills_by_category:
                    drills_by_category[cat] = []
                drills_by_category[cat].append(drill)

        training_days = []
        focus_rotation = position_focus.copy()

        for i, training_date in enumerate(training_dates):
            day_of_week = training_date.weekday()

            # Rotate focus areas
            focus = focus_rotation[i % len(focus_rotation)]

            # Select drills for this focus
            day_drills = []
            if focus in drills_by_category:
                category_drills = drills_by_category[focus][:2]  # Take up to 2 drills
                for drill in category_drills:
                    day_drills.append(
                        PlannedDrillSpec(
                            drill_name=drill.name,
                            duration_minutes=drill.min_duration_minutes,
                            sets=3,
                            reps=10,
                            reason=f"Develops {focus.replace('_', ' ')} skills",
                        )
                    )

            # Add conditioning drill if available
            if "conditioning" in drills_by_category:
                cond_drill = drills_by_category["conditioning"][0]
                day_drills.append(
                    PlannedDrillSpec(
                        drill_name=cond_drill.name,
                        duration_minutes=cond_drill.min_duration_minutes,
                        sets=None,
                        reps=None,
                        reason="End-of-session conditioning",
                    )
                )

            training_days.append(
                TrainingDaySpec(
                    day_of_week=day_of_week,
                    focus_area=focus.replace("_", " ").title(),
                    is_rest_day=False,
                    planned_duration_minutes=profile.minutes_per_session,
                    drills=day_drills,
                )
            )

        return TrainingPlanSpec(
            plan_name=f"Training Plan for {profile.name}",
            focus_theme="Balanced Development",
            training_days=training_days,
            weekly_notes="Focus on quality over quantity. Take rest when needed.",
        )

    def get_insights_from_analysis(
        self, db: Session, player_id: int, limit: int = 5
    ) -> List[str]:
        """
        Extract relevant insights from recent game film analyses.

        This method would query the analysis and feedback tables to find
        recent improvement areas that should inform training plans.
        """
        from app.models.analysis import Analysis, AnalysisStatus, Feedback

        # Get recent completed analyses (assuming player has associated videos)
        # For now, return empty list as we need to establish player-video relationship
        # This would be expanded when video ownership is implemented
        insights = []

        try:
            # Query recent improvement feedback
            recent_feedbacks = (
                db.query(Feedback)
                .join(Feedback.possession)
                .join(Analysis)
                .filter(
                    Analysis.status == AnalysisStatus.COMPLETED,
                    Feedback.is_positive == False,  # Focus on areas to improve
                )
                .order_by(Analysis.completed_at.desc())
                .limit(limit)
                .all()
            )

            for fb in recent_feedbacks:
                if fb.observation and fb.reason:
                    insights.append(f"{fb.observation}: {fb.reason}")

        except Exception as e:
            print(f"Error fetching game insights: {e}")

        return insights
