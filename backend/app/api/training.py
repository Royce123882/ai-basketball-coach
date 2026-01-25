"""
Training Planner API endpoints (Option B).
Handles player profiles, training plans, and drill library.
"""

import json
from datetime import date, datetime, timedelta
from typing import List, Optional

from app.config import get_settings
from app.constants import DEFAULT_DRILLS
from app.db.database import SessionLocal, get_db
from app.models.training import (
    Drill,
    DrillCategory,
    DrillDifficulty,
    PlannedDrill,
    PlanStatus,
    PlayerProfile,
    TrainingDay,
    TrainingPlan,
)
from app.schemas.training import (
    DrillCreate,
    DrillFilter,
    DrillResponse,
    PlannedDrillResponse,
    PlannedDrillUpdate,
    PlayerProfileCreate,
    PlayerProfileResponse,
    PlayerProfileUpdate,
    TrainingDayResponse,
    TrainingDayUpdate,
    TrainingPlanCreate,
    TrainingPlanResponse,
    TrainingPlanStartResponse,
    TrainingPlanSummary,
    WeeklyProgressResponse,
)
from app.services.training_planner import TrainingPlannerService
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy.orm import Session

router = APIRouter()
settings = get_settings()


def get_training_planner() -> TrainingPlannerService:
    return TrainingPlannerService()


# =============================================================================
# Player Profile Endpoints
# =============================================================================


@router.post("/profiles", response_model=PlayerProfileResponse)
async def create_player_profile(
    profile_data: PlayerProfileCreate,
    db: Session = Depends(get_db),
):
    """Create a new player profile."""
    # Convert goals list to JSON
    goals_json = json.dumps([g.value for g in profile_data.primary_goals])

    profile = PlayerProfile(
        name=profile_data.name,
        position=profile_data.position,
        skill_level=profile_data.skill_level,
        primary_goals=goals_json,
        training_days_per_week=profile_data.training_days_per_week,
        minutes_per_session=profile_data.minutes_per_session,
        height_inches=profile_data.height_inches,
        weight_lbs=profile_data.weight_lbs,
    )

    db.add(profile)
    db.commit()
    db.refresh(profile)

    return _format_profile_response(profile)


@router.get("/profiles", response_model=List[PlayerProfileResponse])
async def list_player_profiles(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """List all player profiles."""
    profiles = (
        db.query(PlayerProfile)
        .order_by(PlayerProfile.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [_format_profile_response(p) for p in profiles]


@router.get("/profiles/{profile_id}", response_model=PlayerProfileResponse)
async def get_player_profile(
    profile_id: int,
    db: Session = Depends(get_db),
):
    """Get a player profile by ID."""
    profile = db.query(PlayerProfile).filter(PlayerProfile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Player profile not found")

    return _format_profile_response(profile)


@router.patch("/profiles/{profile_id}", response_model=PlayerProfileResponse)
async def update_player_profile(
    profile_id: int,
    update_data: PlayerProfileUpdate,
    db: Session = Depends(get_db),
):
    """Update a player profile."""
    profile = db.query(PlayerProfile).filter(PlayerProfile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Player profile not found")

    update_dict = update_data.model_dump(exclude_unset=True)

    # Handle goals conversion
    if "primary_goals" in update_dict and update_dict["primary_goals"] is not None:
        update_dict["primary_goals"] = json.dumps(
            [g.value for g in update_dict["primary_goals"]]
        )

    for field, value in update_dict.items():
        setattr(profile, field, value)

    profile.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(profile)

    return _format_profile_response(profile)


@router.delete("/profiles/{profile_id}")
async def delete_player_profile(
    profile_id: int,
    db: Session = Depends(get_db),
):
    """Delete a player profile and all associated training plans."""
    profile = db.query(PlayerProfile).filter(PlayerProfile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Player profile not found")

    db.delete(profile)
    db.commit()

    return {"message": "Player profile deleted successfully"}


def _format_profile_response(profile: PlayerProfile) -> PlayerProfileResponse:
    """Format a PlayerProfile model to response schema."""
    goals = []
    if profile.primary_goals:
        try:
            goals = json.loads(profile.primary_goals)
        except (json.JSONDecodeError, TypeError):
            goals = []

    return PlayerProfileResponse(
        id=profile.id,
        name=profile.name,
        position=profile.position,
        skill_level=profile.skill_level,
        primary_goals=goals,
        training_days_per_week=profile.training_days_per_week,
        minutes_per_session=profile.minutes_per_session,
        height_inches=profile.height_inches,
        weight_lbs=profile.weight_lbs,
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


# =============================================================================
# Training Plan Endpoints
# =============================================================================


async def generate_training_plan_background(
    plan_id: int,
    profile_id: int,
    week_start: date,
    include_game_insights: bool,
    custom_focus: Optional[str],
):
    """Background task to generate a training plan using AI."""
    db = SessionLocal()
    try:
        plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
        profile = db.query(PlayerProfile).filter(PlayerProfile.id == profile_id).first()

        if not plan or not profile:
            return

        try:
            planner = TrainingPlannerService()

            # Get available drills
            drills = db.query(Drill).filter(Drill.is_active == True).all()

            # Get game insights if requested
            game_insights = None
            if include_game_insights:
                game_insights = planner.get_insights_from_analysis(db, profile_id)

            # Generate the plan
            plan_spec = planner.generate_plan(
                profile=profile,
                week_start=week_start,
                available_drills=drills,
                game_insights=game_insights,
                custom_focus=custom_focus,
            )

            # Update plan with generated data
            plan.name = plan_spec.plan_name
            plan.focus_theme = plan_spec.focus_theme
            plan.week_end = week_start + timedelta(days=6)

            if game_insights:
                plan.game_film_insights = json.dumps(game_insights)

            # Create training days and planned drills
            total_duration = 0
            skills_used = set()

            for day_spec in plan_spec.training_days:
                training_date = week_start + timedelta(days=day_spec.day_of_week)

                training_day = TrainingDay(
                    plan_id=plan.id,
                    day_of_week=day_spec.day_of_week,
                    date=training_date,
                    focus_area=day_spec.focus_area,
                    is_rest_day=day_spec.is_rest_day,
                    planned_duration_minutes=day_spec.planned_duration_minutes,
                )
                db.add(training_day)
                db.commit()
                db.refresh(training_day)

                if not day_spec.is_rest_day:
                    total_duration += day_spec.planned_duration_minutes

                # Add planned drills
                for order_idx, drill_spec in enumerate(day_spec.drills):
                    # Find the drill by name
                    drill = (
                        db.query(Drill)
                        .filter(Drill.name == drill_spec.drill_name)
                        .first()
                    )

                    if drill:
                        planned_drill = PlannedDrill(
                            training_day_id=training_day.id,
                            drill_id=drill.id,
                            order_index=order_idx,
                            planned_duration_minutes=drill_spec.duration_minutes,
                            planned_sets=drill_spec.sets,
                            planned_reps=drill_spec.reps,
                            reason=drill_spec.reason,
                        )
                        db.add(planned_drill)

                        # Track skills
                        if drill.targets_skills:
                            try:
                                skills = json.loads(drill.targets_skills)
                                skills_used.update(skills)
                            except (json.JSONDecodeError, TypeError):
                                pass

                db.commit()

            # Finalize plan
            plan.total_duration_minutes = total_duration
            plan.primary_skills = json.dumps(list(skills_used))
            plan.status = PlanStatus.ACTIVE
            db.commit()

        except Exception as e:
            print(f"Training plan generation error: {e}")
            plan.status = PlanStatus.ERROR
            plan.error_message = str(e)
            db.commit()

    finally:
        db.close()


@router.post("/plans", response_model=TrainingPlanStartResponse)
async def create_training_plan(
    plan_data: TrainingPlanCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Create a new training plan (generation runs in background)."""
    # Verify profile exists
    profile = (
        db.query(PlayerProfile).filter(PlayerProfile.id == plan_data.player_id).first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Player profile not found")

    # Create plan record
    plan = TrainingPlan(
        player_id=plan_data.player_id,
        name="Generating...",
        week_start=plan_data.week_start,
        week_end=plan_data.week_start + timedelta(days=6),
        focus_theme=plan_data.focus_theme,
        status=PlanStatus.GENERATING,
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)

    # Generate plan in background
    background_tasks.add_task(
        generate_training_plan_background,
        plan.id,
        plan_data.player_id,
        plan_data.week_start,
        plan_data.include_game_insights,
        plan_data.focus_theme,
    )

    return TrainingPlanStartResponse(
        id=plan.id,
        player_id=plan_data.player_id,
        status=plan.status,
        message="Training plan generation started",
    )


@router.get("/plans/{plan_id}", response_model=TrainingPlanResponse)
async def get_training_plan(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """Get a training plan by ID with all days and drills."""
    plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Training plan not found")

    return _format_plan_response(plan)


@router.get("/plans", response_model=List[TrainingPlanSummary])
async def list_training_plans(
    player_id: Optional[int] = None,
    status: Optional[PlanStatus] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """List training plans with optional filters."""
    query = db.query(TrainingPlan)

    if player_id:
        query = query.filter(TrainingPlan.player_id == player_id)
    if status:
        query = query.filter(TrainingPlan.status == status)

    plans = query.order_by(TrainingPlan.created_at.desc()).offset(skip).limit(limit).all()

    return [_format_plan_summary(p) for p in plans]


@router.delete("/plans/{plan_id}")
async def delete_training_plan(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """Delete a training plan."""
    plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Training plan not found")

    db.delete(plan)
    db.commit()

    return {"message": "Training plan deleted successfully"}


def _format_plan_response(plan: TrainingPlan) -> TrainingPlanResponse:
    """Format a TrainingPlan model to full response schema."""
    primary_skills = []
    if plan.primary_skills:
        try:
            primary_skills = json.loads(plan.primary_skills)
        except (json.JSONDecodeError, TypeError):
            pass

    game_insights = []
    if plan.game_film_insights:
        try:
            game_insights = json.loads(plan.game_film_insights)
        except (json.JSONDecodeError, TypeError):
            pass

    # Format training days with drills
    training_days = []
    for day in plan.training_days:
        planned_drills = []
        for pd in sorted(day.planned_drills, key=lambda x: x.order_index):
            # Format drill info
            equipment = []
            if pd.drill.equipment_needed:
                try:
                    equipment = json.loads(pd.drill.equipment_needed)
                except (json.JSONDecodeError, TypeError):
                    pass

            targets = []
            if pd.drill.targets_skills:
                try:
                    targets = json.loads(pd.drill.targets_skills)
                except (json.JSONDecodeError, TypeError):
                    pass

            drill_response = DrillResponse(
                id=pd.drill.id,
                name=pd.drill.name,
                description=pd.drill.description,
                instructions=pd.drill.instructions,
                category=pd.drill.category,
                difficulty=pd.drill.difficulty,
                min_duration_minutes=pd.drill.min_duration_minutes,
                max_duration_minutes=pd.drill.max_duration_minutes,
                equipment_needed=equipment,
                space_required=pd.drill.space_required,
                coaching_cue=pd.drill.coaching_cue,
                easier_variation=pd.drill.easier_variation,
                harder_variation=pd.drill.harder_variation,
                targets_skills=targets,
            )

            planned_drills.append(
                PlannedDrillResponse(
                    id=pd.id,
                    drill_id=pd.drill_id,
                    order_index=pd.order_index,
                    planned_duration_minutes=pd.planned_duration_minutes,
                    planned_sets=pd.planned_sets,
                    planned_reps=pd.planned_reps,
                    reason=pd.reason,
                    is_completed=pd.is_completed,
                    completed_at=pd.completed_at,
                    actual_duration_minutes=pd.actual_duration_minutes,
                    difficulty_rating=pd.difficulty_rating,
                    player_notes=pd.player_notes,
                    drill=drill_response,
                )
            )

        training_days.append(
            TrainingDayResponse(
                id=day.id,
                day_of_week=day.day_of_week,
                date=day.date,
                focus_area=day.focus_area,
                is_rest_day=day.is_rest_day,
                is_game_day=day.is_game_day,
                planned_duration_minutes=day.planned_duration_minutes,
                actual_duration_minutes=day.actual_duration_minutes,
                is_completed=day.is_completed,
                completed_at=day.completed_at,
                notes=day.notes,
                planned_drills=planned_drills,
            )
        )

    return TrainingPlanResponse(
        id=plan.id,
        player_id=plan.player_id,
        name=plan.name,
        week_start=plan.week_start,
        week_end=plan.week_end,
        focus_theme=plan.focus_theme,
        status=plan.status,
        total_duration_minutes=plan.total_duration_minutes,
        primary_skills=primary_skills,
        game_film_insights=game_insights,
        created_at=plan.created_at,
        completed_at=plan.completed_at,
        error_message=plan.error_message,
        training_days=sorted(training_days, key=lambda x: x.day_of_week),
    )


def _format_plan_summary(plan: TrainingPlan) -> TrainingPlanSummary:
    """Format a TrainingPlan model to summary schema."""
    days_completed = sum(1 for d in plan.training_days if d.is_completed)
    total_days = len([d for d in plan.training_days if not d.is_rest_day])

    return TrainingPlanSummary(
        id=plan.id,
        name=plan.name,
        week_start=plan.week_start,
        week_end=plan.week_end,
        focus_theme=plan.focus_theme,
        status=plan.status,
        total_duration_minutes=plan.total_duration_minutes,
        days_completed=days_completed,
        total_days=total_days,
        created_at=plan.created_at,
    )


# =============================================================================
# Training Day Endpoints
# =============================================================================


@router.patch("/days/{day_id}", response_model=TrainingDayResponse)
async def update_training_day(
    day_id: int,
    update_data: TrainingDayUpdate,
    db: Session = Depends(get_db),
):
    """Update a training day (mark complete, add notes, etc.)."""
    day = db.query(TrainingDay).filter(TrainingDay.id == day_id).first()
    if not day:
        raise HTTPException(status_code=404, detail="Training day not found")

    update_dict = update_data.model_dump(exclude_unset=True)

    # Handle completion timestamp
    if "is_completed" in update_dict and update_dict["is_completed"]:
        update_dict["completed_at"] = datetime.utcnow()

    for field, value in update_dict.items():
        setattr(day, field, value)

    db.commit()
    db.refresh(day)

    # Check if all days are complete
    plan = day.plan
    all_complete = all(d.is_completed or d.is_rest_day for d in plan.training_days)
    if all_complete:
        plan.status = PlanStatus.COMPLETED
        plan.completed_at = datetime.utcnow()
        db.commit()

    # Return formatted response
    return _format_day_response(day)


def _format_day_response(day: TrainingDay) -> TrainingDayResponse:
    """Format a TrainingDay to response schema."""
    planned_drills = []
    for pd in sorted(day.planned_drills, key=lambda x: x.order_index):
        equipment = []
        if pd.drill.equipment_needed:
            try:
                equipment = json.loads(pd.drill.equipment_needed)
            except (json.JSONDecodeError, TypeError):
                pass

        targets = []
        if pd.drill.targets_skills:
            try:
                targets = json.loads(pd.drill.targets_skills)
            except (json.JSONDecodeError, TypeError):
                pass

        drill_response = DrillResponse(
            id=pd.drill.id,
            name=pd.drill.name,
            description=pd.drill.description,
            instructions=pd.drill.instructions,
            category=pd.drill.category,
            difficulty=pd.drill.difficulty,
            min_duration_minutes=pd.drill.min_duration_minutes,
            max_duration_minutes=pd.drill.max_duration_minutes,
            equipment_needed=equipment,
            space_required=pd.drill.space_required,
            coaching_cue=pd.drill.coaching_cue,
            easier_variation=pd.drill.easier_variation,
            harder_variation=pd.drill.harder_variation,
            targets_skills=targets,
        )

        planned_drills.append(
            PlannedDrillResponse(
                id=pd.id,
                drill_id=pd.drill_id,
                order_index=pd.order_index,
                planned_duration_minutes=pd.planned_duration_minutes,
                planned_sets=pd.planned_sets,
                planned_reps=pd.planned_reps,
                reason=pd.reason,
                is_completed=pd.is_completed,
                completed_at=pd.completed_at,
                actual_duration_minutes=pd.actual_duration_minutes,
                difficulty_rating=pd.difficulty_rating,
                player_notes=pd.player_notes,
                drill=drill_response,
            )
        )

    return TrainingDayResponse(
        id=day.id,
        day_of_week=day.day_of_week,
        date=day.date,
        focus_area=day.focus_area,
        is_rest_day=day.is_rest_day,
        is_game_day=day.is_game_day,
        planned_duration_minutes=day.planned_duration_minutes,
        actual_duration_minutes=day.actual_duration_minutes,
        is_completed=day.is_completed,
        completed_at=day.completed_at,
        notes=day.notes,
        planned_drills=planned_drills,
    )


# =============================================================================
# Planned Drill Endpoints
# =============================================================================


@router.patch("/planned-drills/{drill_id}", response_model=PlannedDrillResponse)
async def update_planned_drill(
    drill_id: int,
    update_data: PlannedDrillUpdate,
    db: Session = Depends(get_db),
):
    """Update a planned drill (mark complete, rate difficulty, etc.)."""
    planned_drill = db.query(PlannedDrill).filter(PlannedDrill.id == drill_id).first()
    if not planned_drill:
        raise HTTPException(status_code=404, detail="Planned drill not found")

    update_dict = update_data.model_dump(exclude_unset=True)

    # Handle completion timestamp
    if "is_completed" in update_dict and update_dict["is_completed"]:
        update_dict["completed_at"] = datetime.utcnow()

    for field, value in update_dict.items():
        setattr(planned_drill, field, value)

    db.commit()
    db.refresh(planned_drill)

    # Format response
    equipment = []
    if planned_drill.drill.equipment_needed:
        try:
            equipment = json.loads(planned_drill.drill.equipment_needed)
        except (json.JSONDecodeError, TypeError):
            pass

    targets = []
    if planned_drill.drill.targets_skills:
        try:
            targets = json.loads(planned_drill.drill.targets_skills)
        except (json.JSONDecodeError, TypeError):
            pass

    drill_response = DrillResponse(
        id=planned_drill.drill.id,
        name=planned_drill.drill.name,
        description=planned_drill.drill.description,
        instructions=planned_drill.drill.instructions,
        category=planned_drill.drill.category,
        difficulty=planned_drill.drill.difficulty,
        min_duration_minutes=planned_drill.drill.min_duration_minutes,
        max_duration_minutes=planned_drill.drill.max_duration_minutes,
        equipment_needed=equipment,
        space_required=planned_drill.drill.space_required,
        coaching_cue=planned_drill.drill.coaching_cue,
        easier_variation=planned_drill.drill.easier_variation,
        harder_variation=planned_drill.drill.harder_variation,
        targets_skills=targets,
    )

    return PlannedDrillResponse(
        id=planned_drill.id,
        drill_id=planned_drill.drill_id,
        order_index=planned_drill.order_index,
        planned_duration_minutes=planned_drill.planned_duration_minutes,
        planned_sets=planned_drill.planned_sets,
        planned_reps=planned_drill.planned_reps,
        reason=planned_drill.reason,
        is_completed=planned_drill.is_completed,
        completed_at=planned_drill.completed_at,
        actual_duration_minutes=planned_drill.actual_duration_minutes,
        difficulty_rating=planned_drill.difficulty_rating,
        player_notes=planned_drill.player_notes,
        drill=drill_response,
    )


# =============================================================================
# Drill Library Endpoints
# =============================================================================


@router.get("/drills", response_model=List[DrillResponse])
async def list_drills(
    category: Optional[DrillCategory] = None,
    difficulty: Optional[DrillDifficulty] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """List drills from the library with optional filters."""
    query = db.query(Drill).filter(Drill.is_active == True)

    if category:
        query = query.filter(Drill.category == category)
    if difficulty:
        query = query.filter(Drill.difficulty == difficulty)
    if search:
        query = query.filter(
            Drill.name.ilike(f"%{search}%") | Drill.description.ilike(f"%{search}%")
        )

    drills = query.order_by(Drill.category, Drill.name).all()

    return [_format_drill_response(d) for d in drills]


@router.get("/drills/{drill_id}", response_model=DrillResponse)
async def get_drill(
    drill_id: int,
    db: Session = Depends(get_db),
):
    """Get a drill by ID."""
    drill = db.query(Drill).filter(Drill.id == drill_id).first()
    if not drill:
        raise HTTPException(status_code=404, detail="Drill not found")

    return _format_drill_response(drill)


@router.post("/drills", response_model=DrillResponse)
async def create_drill(
    drill_data: DrillCreate,
    db: Session = Depends(get_db),
):
    """Add a new drill to the library."""
    # Check for duplicate name
    existing = db.query(Drill).filter(Drill.name == drill_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="A drill with this name already exists")

    drill = Drill(
        name=drill_data.name,
        description=drill_data.description,
        instructions=drill_data.instructions,
        category=drill_data.category,
        difficulty=drill_data.difficulty,
        min_duration_minutes=drill_data.min_duration_minutes,
        max_duration_minutes=drill_data.max_duration_minutes,
        equipment_needed=json.dumps(drill_data.equipment_needed) if drill_data.equipment_needed else None,
        space_required=drill_data.space_required,
        coaching_cue=drill_data.coaching_cue,
        easier_variation=drill_data.easier_variation,
        harder_variation=drill_data.harder_variation,
        targets_skills=json.dumps(drill_data.targets_skills) if drill_data.targets_skills else None,
    )

    db.add(drill)
    db.commit()
    db.refresh(drill)

    return _format_drill_response(drill)


@router.post("/drills/seed")
async def seed_default_drills(
    db: Session = Depends(get_db),
):
    """Seed the drill library with default drills."""
    seeded = 0
    skipped = 0

    for drill_data in DEFAULT_DRILLS:
        # Check if drill exists
        existing = db.query(Drill).filter(Drill.name == drill_data["name"]).first()
        if existing:
            skipped += 1
            continue

        drill = Drill(
            name=drill_data["name"],
            description=drill_data["description"],
            instructions=drill_data["instructions"],
            category=DrillCategory(drill_data["category"]),
            difficulty=DrillDifficulty(drill_data["difficulty"]),
            min_duration_minutes=drill_data["min_duration_minutes"],
            max_duration_minutes=drill_data["max_duration_minutes"],
            equipment_needed=json.dumps(drill_data.get("equipment_needed")),
            space_required=drill_data.get("space_required"),
            coaching_cue=drill_data.get("coaching_cue"),
            targets_skills=json.dumps(drill_data.get("targets_skills")),
        )
        db.add(drill)
        seeded += 1

    db.commit()

    return {
        "message": f"Seeded {seeded} drills, skipped {skipped} existing drills",
        "seeded": seeded,
        "skipped": skipped,
    }


def _format_drill_response(drill: Drill) -> DrillResponse:
    """Format a Drill model to response schema."""
    equipment = []
    if drill.equipment_needed:
        try:
            equipment = json.loads(drill.equipment_needed)
        except (json.JSONDecodeError, TypeError):
            pass

    targets = []
    if drill.targets_skills:
        try:
            targets = json.loads(drill.targets_skills)
        except (json.JSONDecodeError, TypeError):
            pass

    return DrillResponse(
        id=drill.id,
        name=drill.name,
        description=drill.description,
        instructions=drill.instructions,
        category=drill.category,
        difficulty=drill.difficulty,
        min_duration_minutes=drill.min_duration_minutes,
        max_duration_minutes=drill.max_duration_minutes,
        equipment_needed=equipment,
        space_required=drill.space_required,
        coaching_cue=drill.coaching_cue,
        easier_variation=drill.easier_variation,
        harder_variation=drill.harder_variation,
        targets_skills=targets,
    )


# =============================================================================
# Progress Tracking Endpoints
# =============================================================================


@router.get("/plans/{plan_id}/progress", response_model=WeeklyProgressResponse)
async def get_plan_progress(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """Get progress summary for a training plan."""
    plan = db.query(TrainingPlan).filter(TrainingPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Training plan not found")

    # Calculate metrics
    total_planned_minutes = 0
    total_actual_minutes = 0
    days_completed = 0
    total_training_days = 0
    drills_completed = 0
    total_drills = 0
    focus_breakdown: dict[str, int] = {}
    notes = []

    for day in plan.training_days:
        if day.is_rest_day:
            continue

        total_training_days += 1
        total_planned_minutes += day.planned_duration_minutes

        if day.is_completed:
            days_completed += 1
            if day.actual_duration_minutes:
                total_actual_minutes += day.actual_duration_minutes
            if day.notes:
                notes.append(day.notes)

        for pd in day.planned_drills:
            total_drills += 1
            if pd.is_completed:
                drills_completed += 1

                # Track focus area breakdown
                category = pd.drill.category.value
                duration = pd.actual_duration_minutes or pd.planned_duration_minutes
                focus_breakdown[category] = focus_breakdown.get(category, 0) + duration

    completion_percentage = (
        (drills_completed / total_drills * 100) if total_drills > 0 else 0
    )

    return WeeklyProgressResponse(
        plan_id=plan.id,
        week_start=plan.week_start,
        week_end=plan.week_end,
        total_planned_minutes=total_planned_minutes,
        total_actual_minutes=total_actual_minutes,
        days_completed=days_completed,
        total_training_days=total_training_days,
        drills_completed=drills_completed,
        total_drills=total_drills,
        completion_percentage=round(completion_percentage, 1),
        focus_area_breakdown=focus_breakdown,
        notes=notes,
    )
