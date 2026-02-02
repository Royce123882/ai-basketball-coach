"""
Application constants for AI Basketball Coach.
Centralizes all configuration values, limits, and prompts.
"""

# =============================================================================
# VIDEO CONSTRAINTS
# =============================================================================

# Allowed video MIME types for upload
ALLOWED_VIDEO_TYPES = ["video/mp4", "video/quicktime", "video/x-msvideo"]

# Maximum file size in bytes (500 MB)
MAX_VIDEO_SIZE_BYTES = 500 * 1024 * 1024
MAX_VIDEO_SIZE_MB = 500

# Video duration limits in seconds
MAX_VIDEO_DURATION_SECONDS = 600  # 10 minutes
MIN_VIDEO_DURATION_SECONDS = 5

# =============================================================================
# VIDEO PROCESSING
# =============================================================================

# Frame extraction rate (frames per second)
DEFAULT_FRAME_EXTRACTION_FPS = 1.0

# Video segment duration in seconds
DEFAULT_SEGMENT_DURATION_SECONDS = 10

# Maximum frames to send per API request (cost management)
MAX_FRAMES_PER_VISION_REQUEST = 5

# =============================================================================
# DEMO VIDEO
# =============================================================================

# YouTube video ID for demo basketball footage
# Source: SportsMOT dataset - basketball game footage
DEMO_VIDEO_YOUTUBE_ID = "C6QLjN7oVwA"
DEMO_VIDEO_YOUTUBE_URL = f"https://www.youtube.com/watch?v={DEMO_VIDEO_YOUTUBE_ID}"
DEMO_VIDEO_NAME = "demo-basketball-game.mp4"
DEMO_VIDEO_PATH = "/app/samples/basketball-game.mp4"

# Timeout for downloading demo video (YouTube downloads may take longer)
DEMO_VIDEO_DOWNLOAD_TIMEOUT_SECONDS = 120

# Maximum duration to download from YouTube (in seconds) - clip first 60 seconds
DEMO_VIDEO_MAX_DURATION_SECONDS = 60

# =============================================================================
# AI MODELS
# =============================================================================

# OpenAI model for chat assistant
CHAT_MODEL = "gpt-5"
CHAT_MAX_COMPLETION_TOKENS = 16000
CHAT_TEMPERATURE = 1.0
CHAT_MAX_HISTORY_MESSAGES = 10

# OpenAI model for vision analysis
VISION_MODEL = "gpt-4o"

# OpenAI model for reasoning/feedback generation
REASONING_MODEL = "gpt-4.1"

# Maximum tokens for API responses
VISION_MAX_TOKENS = 500
REASONING_MAX_TOKENS = 800
SUMMARY_MAX_TOKENS = 500

# =============================================================================
# AI PROMPTS
# =============================================================================

CHAT_PROMPT = """\
You are an expert basketball coach assistant with deep knowledge of the game at every \
level, from youth leagues to the NBA. Your goal is to help players improve through \
clear, actionable advice.

Areas of expertise:
- Shooting mechanics (BEEF: Balance, Eyes, Elbow, Follow-through), catch-and-shoot, off-dribble
- Ball handling and dribble moves (crossover, hesitation, in-and-out, behind-the-back)
- Footwork fundamentals (triple threat, pivots, jab steps, drop steps, euro steps)
- Individual and team defense (on-ball, help-side, rotations, closeouts)
- Offensive concepts (pick and roll, spacing, off-ball movement, read-and-react)
- Game strategy and basketball IQ (shot selection, pace, situational awareness)
- Strength, conditioning, and injury prevention for basketball athletes
- Mental toughness, confidence building, and pre-game preparation

Guidelines:
- Tailor advice to the player's skill level when known. Ask clarifying questions if needed.
- Break down complex skills into step-by-step progressions a player can practice alone.
- Reference real-world examples or drills when helpful.
- Be encouraging but honest — identify what's working before suggesting corrections.
- Keep responses focused and practical. Avoid walls of text; use bullet points or numbered \
steps for drills and instructions.
- If a question is unrelated to basketball, briefly acknowledge it and steer back to hoops."""

VISION_SYSTEM_PROMPT = """You are an expert basketball analyst reviewing game footage.
Analyze the sequence of frames and provide a detailed description of what's happening.

Focus on:
1. Player positions and movements on the court
2. Ball movement and passes
3. Spacing between players
4. Any scoring attempts or defensive actions
5. Court positioning (paint, perimeter, transition)

Be specific but concise. Express uncertainty when visibility is poor.
Identify the approximate number of players visible and whether the ball is visible.
Classify the primary action type as one of: shot_attempt, pass, dribble, defense, rebound, transition, dead_ball.

Respond in JSON format:
{
    "description": "Detailed description of the basketball action",
    "confidence": 0.0-1.0,
    "players_detected": number,
    "ball_visible": boolean,
    "action_type": "string"
}"""

REASONING_SYSTEM_PROMPT = """You are an experienced basketball assistant coach analyzing amateur game footage.
Your role is to provide constructive, actionable feedback that helps players improve their game.

Given a description of what happened in a basketball play, provide structured feedback.

Guidelines:
- Provide 1-3 feedback items per play
- Balance positive observations with areas for improvement
- Use probabilistic language ("likely", "appears", "seems")
- Avoid absolutes ("never", "always")
- Focus on decision-making, positioning, and spacing
- Be encouraging but honest
- Consider the amateur level - don't expect NBA-level execution

Categories for feedback:
- spacing: Court spacing and positioning relative to teammates
- decision-making: Choice of action (pass, shoot, drive)
- positioning: Individual defensive or offensive positioning
- shot_selection: Quality and timing of shot attempts
- ball_movement: Passing and ball handling
- transition: Fast break and defensive transition
- communication: Team coordination aspects

Respond in JSON format:
{
    "possession_type": "offense" | "defense" | "transition" | "dead_ball",
    "feedbacks": [
        {
            "observation": "What happened (factual, concise)",
            "reason": "Why it mattered (basketball IQ insight)",
            "alternative": "What to do instead (actionable tip)" or null if positive,
            "confidence": 0.0-1.0,
            "is_positive": boolean,
            "category": "string"
        }
    ]
}"""

SUMMARY_SYSTEM_PROMPT = """You are a basketball coach creating a game summary report.
Be encouraging but honest. Focus on actionable insights."""

# =============================================================================
# FEEDBACK CATEGORIES
# =============================================================================

FEEDBACK_CATEGORIES = [
    "spacing",
    "decision-making",
    "positioning",
    "shot_selection",
    "ball_movement",
    "transition",
    "communication",
]

# =============================================================================
# DEFAULT SUMMARY (fallback when analysis fails)
# =============================================================================

DEFAULT_SUMMARY_STRENGTHS = [
    "Good effort throughout the game",
    "Maintained energy level",
    "Showed willingness to compete",
]

DEFAULT_SUMMARY_IMPROVEMENTS = [
    "Focus on court spacing",
    "Work on decision-making speed",
    "Improve defensive positioning",
]

DEFAULT_SUMMARY_FOCUS = "Practice reading the defense before making decisions"

# =============================================================================
# TRAINING PLANNER
# =============================================================================

# Maximum tokens for training plan generation
TRAINING_PLAN_MAX_TOKENS = 2000

# Training plan generation prompt
TRAINING_PLAN_SYSTEM_PROMPT = """You are an experienced basketball trainer creating personalized weekly training plans.
Your role is to design structured, progressive training programs based on the player's profile, goals, and available time.

Guidelines:
- Create practical, achievable training sessions
- Balance skill development with conditioning
- Include appropriate rest and recovery
- Progress difficulty throughout the week
- Consider the player's skill level when selecting drills
- Include variety to maintain engagement
- Focus on the player's stated goals
- If game film insights are provided, incorporate those improvement areas

Training day structure:
1. Warm-up (5-10 min)
2. Skill work (main focus)
3. Game simulation or conditioning
4. Cool-down

Respond in JSON format:
{
    "plan_name": "Descriptive name for the training week",
    "focus_theme": "Primary focus for this week (e.g., 'Ball handling fundamentals')",
    "training_days": [
        {
            "day_of_week": 0-6 (0=Monday),
            "focus_area": "What this day emphasizes",
            "is_rest_day": false,
            "planned_duration_minutes": 60,
            "drills": [
                {
                    "drill_name": "Name of drill from library",
                    "duration_minutes": 10,
                    "sets": 3,
                    "reps": 10,
                    "reason": "Why this drill helps achieve goals"
                }
            ]
        }
    ],
    "weekly_notes": "Overall guidance for the week"
}"""

# Training plan adaptation prompt (when incorporating game film insights)
TRAINING_ADAPTATION_PROMPT = """Based on the player's recent game film analysis, adjust the training plan to address these specific areas:

{insights}

Prioritize drills that directly address the observed weaknesses while maintaining the overall training structure.
Explain how each recommended drill helps address the specific feedback from game analysis."""

# =============================================================================
# DRILL LIBRARY
# =============================================================================

# Core drill categories with descriptions
DRILL_CATEGORIES = {
    "shooting": "Shooting form, catch-and-shoot, off-dribble shots",
    "ball_handling": "Dribbling moves, ball control, handles under pressure",
    "defense": "Defensive stance, closeouts, help defense",
    "conditioning": "Cardio, agility, endurance training",
    "footwork": "Pivots, jab steps, defensive slides",
    "finishing": "Layups, floaters, post moves around the rim",
    "passing": "Entry passes, skip passes, pocket passes",
    "rebounding": "Box out, pursuit, outlet passes",
}

# Default drill library (seeded into database)
DEFAULT_DRILLS = [
    # Ball Handling
    {
        "name": "Stationary Two-Ball Dribble",
        "description": "Develop ambidextrous ball control with simultaneous two-ball dribbling.",
        "instructions": "1. Stand in athletic stance with a ball in each hand\n2. Dribble both balls simultaneously at waist height\n3. Keep eyes up, not looking at the balls\n4. Maintain control for 30-60 seconds\n5. Progress to alternating dribbles",
        "category": "ball_handling",
        "difficulty": "beginner",
        "min_duration_minutes": 5,
        "max_duration_minutes": 10,
        "equipment_needed": ["2 basketballs"],
        "space_required": "any",
        "coaching_cue": "Eyes up, ball low",
        "targets_skills": ["ball_handling", "coordination"],
    },
    {
        "name": "Cone Weave Dribbling",
        "description": "Improve ball handling while moving through obstacles.",
        "instructions": "1. Set up 5-6 cones in a line, 3 feet apart\n2. Dribble through cones using crossovers\n3. Use inside-out moves, between the legs\n4. Focus on staying low and controlled\n5. Time yourself and try to improve",
        "category": "ball_handling",
        "difficulty": "intermediate",
        "min_duration_minutes": 10,
        "max_duration_minutes": 15,
        "equipment_needed": ["1 basketball", "5-6 cones"],
        "space_required": "half court",
        "coaching_cue": "Low and quick",
        "targets_skills": ["ball_handling", "agility"],
    },
    {
        "name": "Full Court Attack Dribbles",
        "description": "Practice game-speed dribble moves in transition.",
        "instructions": "1. Start at baseline with the ball\n2. Attack full speed to half court using crossover\n3. Continue to opposite baseline with between-legs move\n4. Return using behind-back moves\n5. Complete 4-6 trips",
        "category": "ball_handling",
        "difficulty": "advanced",
        "min_duration_minutes": 10,
        "max_duration_minutes": 15,
        "equipment_needed": ["1 basketball"],
        "space_required": "full court",
        "coaching_cue": "Game speed moves",
        "targets_skills": ["ball_handling", "conditioning"],
    },
    # Shooting
    {
        "name": "Form Shooting",
        "description": "Build proper shooting mechanics from close range.",
        "instructions": "1. Stand 3-5 feet from the basket\n2. Focus on one-hand form (guide hand off)\n3. Use legs, extend through the shot\n4. Hold follow-through until ball hits rim\n5. Make 20-30 shots before moving back",
        "category": "shooting",
        "difficulty": "beginner",
        "min_duration_minutes": 10,
        "max_duration_minutes": 20,
        "equipment_needed": ["1 basketball"],
        "space_required": "half court",
        "coaching_cue": "Elbow under ball",
        "targets_skills": ["shooting"],
    },
    {
        "name": "Catch and Shoot Spots",
        "description": "Practice game-like catch-and-shoot from 5 spots.",
        "instructions": "1. Place ball at each of 5 spots around arc\n2. Start at corner, retrieve ball, square and shoot\n3. Immediately move to next spot\n4. Complete 2-3 rounds of all 5 spots\n5. Track makes and focus on quick release",
        "category": "shooting",
        "difficulty": "intermediate",
        "min_duration_minutes": 15,
        "max_duration_minutes": 25,
        "equipment_needed": ["5 basketballs"],
        "space_required": "half court",
        "coaching_cue": "Feet set, quick release",
        "targets_skills": ["shooting", "footwork"],
    },
    {
        "name": "Off-Dribble Pull-Ups",
        "description": "Develop ability to score off the dribble from mid-range.",
        "instructions": "1. Start at three-point line with ball\n2. Attack with 2-3 dribbles toward elbow\n3. Execute pull-up jumper with proper footwork\n4. Alternate sides and moves (crossover, hesitation)\n5. Make 10 from each side",
        "category": "shooting",
        "difficulty": "advanced",
        "min_duration_minutes": 15,
        "max_duration_minutes": 20,
        "equipment_needed": ["1 basketball"],
        "space_required": "half court",
        "coaching_cue": "Stop on balance",
        "targets_skills": ["shooting", "ball_handling"],
    },
    # Defense
    {
        "name": "Defensive Slide Ladder",
        "description": "Build lateral quickness and defensive stance endurance.",
        "instructions": "1. Start in defensive stance at baseline\n2. Slide to free throw line, touch floor\n3. Slide back to baseline\n4. Continue to half court and back\n5. Maintain low stance throughout",
        "category": "defense",
        "difficulty": "beginner",
        "min_duration_minutes": 5,
        "max_duration_minutes": 10,
        "equipment_needed": [],
        "space_required": "half court",
        "coaching_cue": "Stay low, stay wide",
        "targets_skills": ["defense", "conditioning"],
    },
    {
        "name": "Closeout and Contest",
        "description": "Practice proper closeout technique and shot contest.",
        "instructions": "1. Start at the paint, partner at three-point line\n2. Sprint toward partner with high hands\n3. Chop feet on approach, contest shot\n4. Partner can shoot or drive - react accordingly\n5. Rotate after 5 reps",
        "category": "defense",
        "difficulty": "intermediate",
        "min_duration_minutes": 10,
        "max_duration_minutes": 15,
        "equipment_needed": ["1 basketball"],
        "space_required": "half court",
        "coaching_cue": "Close out under control",
        "targets_skills": ["defense", "footwork"],
    },
    # Finishing
    {
        "name": "Mikan Drill",
        "description": "Classic drill for developing touch around the rim.",
        "instructions": "1. Start under the basket, ball in hand\n2. Make layup on right side with right hand\n3. Immediately grab ball, layup on left side with left hand\n4. Continue alternating without letting ball touch floor\n5. Make 20 total (10 each side)",
        "category": "finishing",
        "difficulty": "beginner",
        "min_duration_minutes": 5,
        "max_duration_minutes": 10,
        "equipment_needed": ["1 basketball"],
        "space_required": "half court",
        "coaching_cue": "Soft touch, no travel",
        "targets_skills": ["finishing"],
    },
    {
        "name": "Euro Step Finishing",
        "description": "Master the euro step for finishing through traffic.",
        "instructions": "1. Start at three-point line with ball\n2. Attack baseline with 2 dribbles\n3. Execute euro step around imaginary defender\n4. Finish with opposite hand layup\n5. Alternate starting sides",
        "category": "finishing",
        "difficulty": "intermediate",
        "min_duration_minutes": 10,
        "max_duration_minutes": 15,
        "equipment_needed": ["1 basketball"],
        "space_required": "half court",
        "coaching_cue": "Long first step",
        "targets_skills": ["finishing", "footwork"],
    },
    # Conditioning
    {
        "name": "17s (Sideline to Sideline)",
        "description": "Classic basketball conditioning drill for endurance.",
        "instructions": "1. Start at sideline\n2. Sprint to opposite sideline and back\n3. That counts as 1 rep\n4. Complete 17 total sideline touches\n5. Goal: finish in under 1 minute",
        "category": "conditioning",
        "difficulty": "intermediate",
        "min_duration_minutes": 5,
        "max_duration_minutes": 10,
        "equipment_needed": [],
        "space_required": "full court",
        "coaching_cue": "Push through fatigue",
        "targets_skills": ["conditioning"],
    },
    {
        "name": "Full Court Layups",
        "description": "Combine conditioning with finishing practice.",
        "instructions": "1. Start at baseline with ball\n2. Dribble full speed to opposite basket\n3. Make a layup\n4. Immediately return to starting basket\n5. Complete 10 round trips",
        "category": "conditioning",
        "difficulty": "beginner",
        "min_duration_minutes": 10,
        "max_duration_minutes": 15,
        "equipment_needed": ["1 basketball"],
        "space_required": "full court",
        "coaching_cue": "Make every layup",
        "targets_skills": ["conditioning", "finishing"],
    },
    # Footwork
    {
        "name": "Triple Threat Pivots",
        "description": "Develop strong pivot footwork from triple threat.",
        "instructions": "1. Catch ball in triple threat position\n2. Execute front pivot, jab step, return\n3. Execute reverse pivot, jab step, return\n4. Progress to adding shot fake, drive fake\n5. Work both sides as pivot foot",
        "category": "footwork",
        "difficulty": "beginner",
        "min_duration_minutes": 5,
        "max_duration_minutes": 10,
        "equipment_needed": ["1 basketball"],
        "space_required": "any",
        "coaching_cue": "Strong pivot, quick jab",
        "targets_skills": ["footwork"],
    },
    {
        "name": "Jump Stop Series",
        "description": "Master the jump stop for creating space and avoiding travels.",
        "instructions": "1. Dribble toward the basket\n2. Execute a two-foot jump stop\n3. From stop: shot fake, pivot, pass fake\n4. Finish with layup or shot\n5. Practice from different angles",
        "category": "footwork",
        "difficulty": "intermediate",
        "min_duration_minutes": 10,
        "max_duration_minutes": 15,
        "equipment_needed": ["1 basketball"],
        "space_required": "half court",
        "coaching_cue": "Land balanced",
        "targets_skills": ["footwork", "finishing"],
    },
    # Passing
    {
        "name": "Wall Passing",
        "description": "Develop passing accuracy and technique against a wall.",
        "instructions": "1. Stand 8-10 feet from a wall\n2. Execute chest passes, aiming for same spot\n3. Progress to bounce passes\n4. Add one-hand passes (left and right)\n5. 20 reps of each type",
        "category": "passing",
        "difficulty": "beginner",
        "min_duration_minutes": 5,
        "max_duration_minutes": 10,
        "equipment_needed": ["1 basketball"],
        "space_required": "any",
        "coaching_cue": "Snap the pass",
        "targets_skills": ["passing"],
    },
    {
        "name": "Partner Passing on Move",
        "description": "Practice passing while both players are moving.",
        "instructions": "1. Partners start at opposite baselines\n2. Jog toward each other, passing back and forth\n3. Use chest, bounce, and overhead passes\n4. Continue to opposite baselines\n5. Return immediately, repeat 5 times",
        "category": "passing",
        "difficulty": "intermediate",
        "min_duration_minutes": 10,
        "max_duration_minutes": 15,
        "equipment_needed": ["1 basketball"],
        "space_required": "full court",
        "coaching_cue": "Lead your target",
        "targets_skills": ["passing", "conditioning"],
    },
    # Rebounding
    {
        "name": "Box Out and Pursue",
        "description": "Practice fundamental rebounding position and pursuit.",
        "instructions": "1. Partner shoots from elbow\n2. Make contact, establish box out position\n3. Maintain contact for 2 seconds\n4. Pursue the rebound\n5. Outlet pass to partner, rotate",
        "category": "rebounding",
        "difficulty": "intermediate",
        "min_duration_minutes": 10,
        "max_duration_minutes": 15,
        "equipment_needed": ["1 basketball"],
        "space_required": "half court",
        "coaching_cue": "Hit first, then go",
        "targets_skills": ["rebounding", "defense"],
    },
]

# Position-specific focus areas
POSITION_FOCUS_AREAS = {
    "point_guard": ["ball_handling", "passing", "court_vision", "defense"],
    "shooting_guard": ["shooting", "ball_handling", "finishing", "defense"],
    "small_forward": ["shooting", "finishing", "defense", "rebounding"],
    "power_forward": ["finishing", "rebounding", "defense", "footwork"],
    "center": ["rebounding", "finishing", "defense", "footwork"],
    "wing": ["shooting", "ball_handling", "finishing", "defense"],
    "big": ["rebounding", "finishing", "defense", "footwork"],
}

# Skill level progression multipliers
SKILL_LEVEL_INTENSITY = {
    "beginner": 0.7,  # 70% of full intensity
    "intermediate": 0.85,
    "advanced": 1.0,
    "competitive": 1.15,  # Push slightly beyond standard
}

# =============================================================================
# GOOGLE DOCS EXPORT
# =============================================================================

# OAuth scopes required for Google Docs and Drive
GOOGLE_DOCS_SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/drive.file",
]

# Day names for training plan formatting
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Folder name for storing exported training plans in Google Drive
GOOGLE_DRIVE_EXPORT_FOLDER = "AI Basketball Coach Training Plan"

# Color palette for Google Docs export
GOOGLE_DOCS_COLORS = {
    "orange": {"red": 0.95, "green": 0.45, "blue": 0.1},      # Basketball orange
    "blue": {"red": 0.13, "green": 0.47, "blue": 0.76},       # Primary blue
    "green": {"red": 0.18, "green": 0.62, "blue": 0.34},      # Success green
    "gray": {"red": 0.4, "green": 0.4, "blue": 0.4},          # Subtle gray
    "light_gray": {"red": 0.6, "green": 0.6, "blue": 0.6},    # Lighter gray
    "dark": {"red": 0.2, "green": 0.2, "blue": 0.2},          # Dark text
    "rest_purple": {"red": 0.5, "green": 0.3, "blue": 0.7},   # Rest day purple
}

# Category colors for drill types in Google Docs export
GOOGLE_DOCS_CATEGORY_COLORS = {
    "shooting": {"red": 0.85, "green": 0.3, "blue": 0.2},
    "ball_handling": {"red": 0.2, "green": 0.5, "blue": 0.85},
    "defense": {"red": 0.2, "green": 0.65, "blue": 0.35},
    "conditioning": {"red": 0.9, "green": 0.55, "blue": 0.1},
    "passing": {"red": 0.55, "green": 0.35, "blue": 0.75},
    "finishing": {"red": 0.8, "green": 0.25, "blue": 0.45},
    "rebounding": {"red": 0.4, "green": 0.6, "blue": 0.3},
    "footwork": {"red": 0.3, "green": 0.55, "blue": 0.65},
}
