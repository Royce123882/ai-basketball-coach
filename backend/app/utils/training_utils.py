"""
Utility functions for training plan generation.
Handles data fetching, persistence, and related operations.
"""

from datetime import date, timedelta
from typing import List, Optional

from app.models.training import (
    Drill,
    PlannedDrill,
    PlanStatus,
    TrainingDay,
    TrainingPlan,
)
from app.services.training_planner import TrainingPlannerService, TrainingPlanSpec
from sqlalchemy.orm import Session


def fetch_plan_generation_data(
    db: Session,
    planner: TrainingPlannerService,
    profile_id: int,
    include_game_insights: bool,
) -> tuple[List[Drill], Optional[List[str]]]:
    """
    Fetch the data needed for plan generation.

    Args:
        db: Database session
        planner: Training planner service instance
        profile_id: ID of the player profile
        include_game_insights: Whether to fetch game insights

    Returns:
        Tuple of (active_drills, game_insights)
    """
    drills = db.query(Drill).filter(Drill.is_active == True).all()

    game_insights = None
    if include_game_insights:
        game_insights = planner.get_insights_from_analysis(db, profile_id)

    return drills, game_insights


def persist_training_plan(
    db: Session,
    plan: TrainingPlan,
    plan_spec: TrainingPlanSpec,
    week_start: date,
    game_insights: Optional[List[str]],
) -> None:
    """
    Persist the generated plan spec to the database.

    Creates TrainingDay and PlannedDrill records, and updates the TrainingPlan.

    Args:
        db: Database session
        plan: The TrainingPlan record to update
        plan_spec: The generated plan specification from AI
        week_start: Start date of the training week
        game_insights: Optional list of game insights used in generation
    """
    # Update plan with generated data
    plan.name = plan_spec.plan_name
    plan.focus_theme = plan_spec.focus_theme
    plan.week_end = week_start + timedelta(days=6)

    if game_insights:
        plan.game_film_insights = game_insights

    # Create training days and planned drills
    total_duration = 0
    skills_used: set[str] = set()

    for day_spec in plan_spec.training_days:
        training_day = _create_training_day(db, plan.id, day_spec, week_start)

        if not day_spec.is_rest_day:
            total_duration += day_spec.planned_duration_minutes

        # Add planned drills and track skills
        day_skills = _create_planned_drills(db, training_day.id, day_spec.drills)
        skills_used.update(day_skills)

        db.commit()

    # Finalize plan
    plan.total_duration_minutes = total_duration
    plan.primary_skills = list(skills_used)
    plan.status = PlanStatus.ACTIVE
    db.commit()


def _create_training_day(
    db: Session,
    plan_id: int,
    day_spec,
    week_start: date,
) -> TrainingDay:
    """Create a single TrainingDay record from a day spec."""
    training_date = week_start + timedelta(days=day_spec.day_of_week)

    training_day = TrainingDay(
        plan_id=plan_id,
        day_of_week=day_spec.day_of_week,
        date=training_date,
        focus_area=day_spec.focus_area,
        is_rest_day=day_spec.is_rest_day,
        planned_duration_minutes=day_spec.planned_duration_minutes,
    )
    db.add(training_day)
    db.commit()
    db.refresh(training_day)

    return training_day


def _create_planned_drills(
    db: Session,
    training_day_id: int,
    drill_specs: List,
) -> set[str]:
    """
    Create PlannedDrill records for a training day.

    Args:
        db: Database session
        training_day_id: ID of the training day
        drill_specs: List of drill specifications from the plan

    Returns:
        Set of skill names targeted by the drills.
    """
    skills_used: set[str] = set()

    for order_idx, drill_spec in enumerate(drill_specs):
        drill = db.query(Drill).filter(Drill.name == drill_spec.drill_name).first()

        if drill:
            planned_drill = PlannedDrill(
                training_day_id=training_day_id,
                drill_id=drill.id,
                order_index=order_idx,
                planned_duration_minutes=drill_spec.duration_minutes,
                planned_sets=drill_spec.sets,
                planned_reps=drill_spec.reps,
                reason=drill_spec.reason,
            )
            db.add(planned_drill)

            if drill.targets_skills:
                skills_used.update(drill.targets_skills)

    return skills_used
