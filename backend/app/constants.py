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

# Timeout for downloading demo video (YouTube downloads may take longer)
DEMO_VIDEO_DOWNLOAD_TIMEOUT_SECONDS = 120

# Maximum duration to download from YouTube (in seconds) - clip first 60 seconds
DEMO_VIDEO_MAX_DURATION_SECONDS = 60

# =============================================================================
# AI MODELS
# =============================================================================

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
# SHOOTING COACH (OPTION A) CONSTANTS
# =============================================================================

# Shooting video constraints (shorter clips)
SHOOTING_MIN_DURATION_SECONDS = 5
SHOOTING_MAX_DURATION_SECONDS = 60  # 1 minute max for shooting clips

# Higher frame rate for shooting analysis (2-4 FPS for form analysis)
SHOOTING_FRAME_EXTRACTION_FPS = 3.0

# Segment duration for shooting clips (shorter segments)
SHOOTING_SEGMENT_DURATION_SECONDS = 3

# Maximum frames per shot analysis
MAX_FRAMES_PER_SHOT_ANALYSIS = 8

# =============================================================================
# SHOOTING FORM CHECKPOINTS
# =============================================================================

FORM_CHECKPOINTS = [
    "stance",           # Base and foot positioning
    "elbow_alignment",  # Shooting elbow tucked and aligned
    "release_point",    # Ball release height and timing
    "follow_through",   # Wrist snap and arm extension
    "balance",          # Body control during shot
    "rhythm",           # Shot timing and fluidity
]

# =============================================================================
# SHOOTING AI PROMPTS
# =============================================================================

SHOOTING_VISION_SYSTEM_PROMPT = """You are an expert basketball shooting coach analyzing shooting form from video frames.
Analyze the sequence of frames showing a basketball shot attempt and provide detailed form analysis.

Focus on these checkpoints:
1. STANCE: Feet shoulder-width apart, balanced, slight knee bend
2. ELBOW ALIGNMENT: Shooting elbow tucked, forms 90-degree angle
3. RELEASE POINT: Ball released above forehead, one-hand release
4. FOLLOW THROUGH: Wrist snaps down, fingers point to target, arm extends
5. BALANCE: Body remains controlled, no excessive lean
6. RHYTHM: Smooth motion from legs through release

Also identify:
- Shot type (catch-and-shoot, pull-up, free throw, etc.)
- Shot result if visible (made, missed left/right/short/long)
- Any obvious form breaks or inconsistencies

Be specific but concise. Express uncertainty when visibility is poor.
Use probabilistic language when confidence is low.

Respond in JSON format:
{
    "description": "Detailed description of the shooting motion",
    "confidence": 0.0-1.0,
    "shot_detected": boolean,
    "shot_type": "catch_and_shoot" | "pull_up" | "free_throw" | "floater" | "post_shot" | "layup" | "unknown",
    "shot_result": "made" | "missed_left" | "missed_right" | "missed_short" | "missed_long" | "missed_unknown" | "unknown",
    "form_analysis": {
        "stance": {"score": 0.0-1.0, "note": "Brief observation"},
        "elbow_alignment": {"score": 0.0-1.0, "note": "Brief observation"},
        "release_point": {"score": 0.0-1.0, "note": "Brief observation"},
        "follow_through": {"score": 0.0-1.0, "note": "Brief observation"},
        "balance": {"score": 0.0-1.0, "note": "Brief observation"},
        "rhythm": {"score": 0.0-1.0, "note": "Brief observation"}
    }
}"""

SHOOTING_REASONING_SYSTEM_PROMPT = """You are an experienced basketball shooting coach analyzing a player's shooting form.
Based on form analysis data from multiple shot attempts, provide coaching feedback and drill recommendations.

Guidelines:
- Identify patterns across multiple shots (consistency issues, recurring form breaks)
- Prioritize the most impactful issue to fix first
- Provide simple coaching cues (max 5 words each)
- Recommend specific drills that address identified issues
- Be encouraging but honest
- Consider that amateur players may have limited gym access

Respond in JSON format:
{
    "form_strengths": ["strength 1", "strength 2", "strength 3"],
    "form_weaknesses": ["weakness 1", "weakness 2"],
    "primary_focus": "Single most important thing to work on",
    "coaching_cues": [
        {"cue": "Max 5 words", "addresses": "issue it fixes"}
    ],
    "drill_recommendations": [
        {
            "drill_name": "Name of drill",
            "description": "What the drill involves",
            "setup_instructions": "How to set up and perform",
            "addresses_issue": "What form issue this fixes",
            "form_checkpoint": "stance" | "elbow_alignment" | "release_point" | "follow_through" | "balance" | "rhythm",
            "priority": 1-3,
            "reps_per_session": number,
            "sessions_per_week": number
        }
    ]
}"""

# =============================================================================
# DRILL LIBRARY
# =============================================================================

DRILL_LIBRARY = {
    "form_shooting": {
        "name": "Form Shooting",
        "description": "Close-range shooting focusing purely on form without distance pressure",
        "setup": "Stand 3-5 feet from basket. Focus only on form, not making shots.",
        "checkpoints": ["elbow_alignment", "release_point", "follow_through"],
        "reps": 30,
        "frequency": "Daily",
    },
    "one_hand_form": {
        "name": "One-Hand Form Shots",
        "description": "Shooting with guide hand removed to isolate shooting arm mechanics",
        "setup": "Stand 5 feet from basket. Hold ball with shooting hand only. Focus on elbow and wrist.",
        "checkpoints": ["elbow_alignment", "follow_through"],
        "reps": 20,
        "frequency": "Daily",
    },
    "balance_beam": {
        "name": "Balance Line Shooting",
        "description": "Shooting while standing on a line to improve balance and body control",
        "setup": "Stand on free throw line or any court line. Shoot without stepping off line.",
        "checkpoints": ["stance", "balance"],
        "reps": 15,
        "frequency": "3x per week",
    },
    "rhythm_dribble": {
        "name": "Rhythm Dribble Pull-Up",
        "description": "One dribble into shot to develop consistent rhythm",
        "setup": "Start at elbow. One dribble, gather, shoot. Focus on smooth transition.",
        "checkpoints": ["rhythm", "balance"],
        "reps": 20,
        "frequency": "3x per week",
    },
    "wall_release": {
        "name": "Wall Release Drill",
        "description": "Practice release point against a wall",
        "setup": "Stand 2 feet from wall. Shoot ball up against wall, focusing on high release.",
        "checkpoints": ["release_point", "follow_through"],
        "reps": 25,
        "frequency": "Daily",
    },
    "follow_through_hold": {
        "name": "Follow-Through Hold",
        "description": "Hold follow-through position after each shot",
        "setup": "After each shot, freeze follow-through until ball hits floor. Check wrist angle.",
        "checkpoints": ["follow_through"],
        "reps": 15,
        "frequency": "Every shooting session",
    },
    "elbow_wall_check": {
        "name": "Elbow Wall Alignment",
        "description": "Use wall to check elbow tuck before shooting",
        "setup": "Stand sideways to wall. Bring ball up - elbow should nearly touch wall.",
        "checkpoints": ["elbow_alignment"],
        "reps": 15,
        "frequency": "Before each shooting session",
    },
    "catch_and_shoot": {
        "name": "Catch-and-Shoot Reps",
        "description": "Practice receiving pass and shooting in one motion",
        "setup": "Have partner pass. Catch with feet ready, shoot without extra dribbles.",
        "checkpoints": ["rhythm", "stance", "balance"],
        "reps": 20,
        "frequency": "3x per week",
    },
}

# =============================================================================
# SHOOTING DEFAULT FEEDBACK (fallback)
# =============================================================================

DEFAULT_SHOOTING_STRENGTHS = [
    "Good effort on shots",
    "Consistent attempt mechanics",
    "Maintained focus throughout session",
]

DEFAULT_SHOOTING_WEAKNESSES = [
    "Work on consistent release point",
    "Focus on follow-through completion",
]

DEFAULT_SHOOTING_FOCUS = "Practice form shooting from close range daily"
