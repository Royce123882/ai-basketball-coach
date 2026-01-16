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
