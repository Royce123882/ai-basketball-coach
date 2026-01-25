# AI Basketball Coach - Usage Guidelines

## Getting Started

### 1. Access the Application

Open your browser and navigate to:
- **Web App**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs

### 2. Home Page Overview

The home page provides two main entry points:
- **Game Film Analysis** - Click to go to `/upload` for AI-powered video analysis
- **Training Planner** - Click to go to `/training` for personalized training plans

## Game Film Analysis

### Upload Your Game Footage

From the home page, click **"Game Film Analysis"** to navigate to the upload page (`/upload`).

**Try Demo**: On the upload page, you can also click **"Try Demo Video"** to see the analysis feature in action with a sample basketball video.

### Video Requirements

#### Supported Formats
- MP4 (recommended)
- MOV (QuickTime)

#### Specifications
| Requirement | Value |
|-------------|-------|
| Maximum duration | 10 minutes |
| Maximum file size | 500MB |
| Minimum duration | 5 seconds |

#### Tips for Best Results

**Camera Position**
- Position camera at mid-court or corner of the court
- Ensure the camera captures at least half-court view
- Avoid excessive zooming during play

**Video Quality**
- Stable footage produces better analysis (use a tripod if possible)
- Good lighting helps the AI identify players and ball movement
- Higher resolution (720p+) improves player detection

**Content**
- Full-speed gameplay works best
- Include multiple possessions for comprehensive feedback
- Both offensive and defensive plays are analyzed

### Understanding Your Analysis

#### Analysis Process

When you upload a video, the system processes it through several stages:

1. **Uploading** - Video transfers to storage
2. **Processing** - Metadata extraction and validation
3. **Extracting Frames** - Video segmented into 10-second chunks
4. **Analyzing Vision** - AI examines player positions and movements
5. **Generating Feedback** - Basketball coaching insights created
6. **Generating Summary** - Overall game summary produced

#### Timeline View

The timeline shows your video divided into possessions:

| Color | Possession Type |
|-------|-----------------|
| Blue | Offense |
| Red | Defense |
| Yellow | Transition |
| Gray | Dead Ball |

**Interactions:**
- Click any possession marker to jump to that moment
- The white line indicates current playback position
- Selected possession is highlighted with a white border

#### Feedback Cards

Each possession includes structured feedback:

**Positive Feedback (Green)**
- Things you did well
- Good decisions and positioning

**Improvement Feedback (Amber)**
- Areas to work on
- Includes "Try:" suggestions for alternatives

**Feedback Structure:**
- **Observation**: What happened (factual description)
- **Reason**: Why it matters (basketball IQ insight)
- **Alternative**: What to do differently (actionable tip)

**Categories:**
- `spacing` - Court positioning relative to teammates
- `decision-making` - Choice of action (pass, shoot, drive)
- `positioning` - Individual offensive/defensive position
- `shot_selection` - Quality and timing of shots
- `ball_movement` - Passing and handling
- `transition` - Fast break and defensive transition

#### Summary Report

After analysis completes, view the Summary tab for:

**Stats Overview**
- Total possessions analyzed
- Number of positive observations
- Number of improvement suggestions

**3 Strengths** - What you did well during the game

**3 Areas to Improve** - Priority items to work on in practice

**Focus for Next Game** - One specific thing to concentrate on

---

## AI Training Planner

The Training Planner creates personalized weekly workout schedules based on your position, skill level, and goals.

### Accessing the Training Planner

From the home page, click **"Training Planner"** to navigate to the training page (`/training`).

### Creating a Player Profile

On the training page, click **"Create Your Player Profile"** (or **"Create New Profile"** if you already have profiles). Fill in the form:

#### Profile Information
- **Player Name**: Your name
- **Position**: Point Guard, Shooting Guard, Small Forward, Power Forward, Center, Wing, or Big
- **Skill Level**: Beginner, Intermediate, Advanced, or Competitive

#### Training Goals
Select up to 3 training goals:
- Shooting
- Ball Handling
- Defense
- Conditioning
- Court Vision
- Finishing
- Rebounding

#### Schedule
- **Days per Week**: 1-7 training days
- **Minutes per Session**: 30, 45, 60, 75, 90, or 120 minutes

### Using Your Training Plan

After creating a profile, you'll be taken to the profile page (`/training/{profileId}`). From there you can:

1. **Generate a New Plan** - AI creates a weekly training schedule
2. **View Training Days** - See drills for each day
3. **Track Progress** - Mark drills and days as complete

#### Training Day View

Each training day includes:
- **Focus Area** - The skill emphasis for that day
- **Planned Drills** - Ordered list of exercises
- **Duration** - Time allocated for each drill
- **Drill Details**:
  - Instructions
  - Sets/Reps (if applicable)
  - Coaching cues
  - Easier/harder variations

#### Completing Drills

For each drill, you can:
- Mark as complete
- Rate difficulty (1-5)
- Add personal notes
- Track actual duration

#### Exporting to Google Docs

You can export your training plan to Google Docs for easy sharing, printing, or offline access.

1. **Click "Export to Google Docs"** - Button appears on active or completed plans
2. **Authorize with Google** - You'll be redirected to Google to grant permission
3. **View Your Document** - After authorization, the document opens automatically

The exported document includes:
- Plan name and week dates
- Focus theme and total duration
- Game film insights (if included)
- Daily schedules with all drills
- Instructions, sets/reps, and coaching cues

**Requirements**: Google Docs export requires `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` to be configured. See the README for setup instructions.

### Drill Library

The system includes a curated library of basketball drills across categories:
- Shooting
- Ball Handling
- Defense
- Conditioning
- Footwork
- Finishing
- Passing
- Rebounding

Each drill is tagged with:
- Difficulty level (Beginner/Intermediate/Advanced)
- Required equipment
- Space requirements
- Target skills

---

## Best Practices

### For Players

1. **Record regularly** - Upload footage from each game to track progress
2. **Focus on one thing** - Use the "Focus for Next Game" as your priority
3. **Review with video** - Click timestamps to see exactly what the AI is referring to
4. **Follow training plans** - Complete the AI-generated workouts consistently
5. **Track patterns** - Notice if the same feedback appears across multiple games

### For Coaches

1. **Share specific moments** - Use timestamps to reference plays in team meetings
2. **Prioritize feedback** - Focus on high-confidence observations
3. **Balance positive/negative** - Use strengths to reinforce good habits
4. **Assign training plans** - Create profiles for players with customized goals

### For Teams

1. **Analyze different players** - Each player can upload their perspective
2. **Compare feedback** - Look for common team-wide improvement areas
3. **Track progress** - Re-upload similar game situations to measure improvement

---

## Troubleshooting

### Upload Issues

**"File too large"**
- Compress video or trim to under 500MB
- Use video editing software to reduce resolution

**"Invalid file type"**
- Convert video to MP4 format
- Use tools like HandBrake for conversion

**Upload stuck**
- Check internet connection
- Refresh page and try again
- Try a smaller file first

### Analysis Issues

**"Analysis failed"**
- Video may be corrupted - try re-encoding
- Check that video contains actual basketball footage
- Ensure video is not too dark or blurry

**Low confidence scores**
- Camera angle may not show enough court
- Video quality may be too low
- Fast motion or poor lighting affects accuracy

**Missing possessions**
- Very short plays may be grouped together
- Dead ball time is detected but may have limited feedback

### Training Planner Issues

**"Failed to create profile"**
- Check that all required fields are filled
- Ensure the backend service is running

**"Plan generation failed"**
- The drill library may need to be seeded
- Check API connectivity

### Playback Issues

**Video won't play**
- Try a different browser (Chrome recommended)
- Check that video format is supported
- Clear browser cache

**Timeline not syncing**
- Click directly on the timeline to resync
- Refresh the page if issues persist

---

## API Usage

For developers integrating with the API:

### Video & Analysis

#### Upload Video
```bash
curl -X POST "http://localhost:8000/api/videos/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_video.mp4"
```

#### Start Analysis
```bash
curl -X POST "http://localhost:8000/api/analysis/start/{video_id}"
```

#### Get Results
```bash
curl "http://localhost:8000/api/analysis/{analysis_id}"
```

#### Get Summary
```bash
curl "http://localhost:8000/api/analysis/{analysis_id}/summary"
```

### Training Planner

#### Create Player Profile
```bash
curl -X POST "http://localhost:8000/api/training/profiles" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John",
    "position": "point_guard",
    "skill_level": "intermediate",
    "primary_goals": ["shooting", "ball_handling"],
    "training_days_per_week": 4,
    "minutes_per_session": 60
  }'
```

#### List Profiles
```bash
curl "http://localhost:8000/api/training/profiles"
```

#### Create Training Plan
```bash
curl -X POST "http://localhost:8000/api/training/plans" \
  -H "Content-Type: application/json" \
  -d '{
    "player_id": 1,
    "week_start": "2025-01-27",
    "include_game_insights": true
  }'
```

#### Get Training Plan
```bash
curl "http://localhost:8000/api/training/plans/{plan_id}"
```

#### Seed Drill Library
```bash
curl -X POST "http://localhost:8000/api/training/drills/seed"
```

#### List Drills
```bash
curl "http://localhost:8000/api/training/drills"
```

#### Export Training Plan to Google Docs
```bash
# Initialize export (returns OAuth authorization URL)
curl "http://localhost:8000/api/export/google-docs/init/{plan_id}"

# After OAuth callback, the document is created automatically
# User is redirected to the new Google Doc
```

---

## Feedback Categories Explained

### Spacing
Refers to how players position themselves relative to teammates and defenders. Good spacing creates passing lanes and driving opportunities.

**Example feedback:**
> "Players bunched on the weak side, collapsing the lane."
> Try: "Spread to the corners to create driving lanes for the ball handler."

### Decision-Making
Evaluates the choices made during play - when to shoot, pass, or drive.

**Example feedback:**
> "Forced a contested shot with an open teammate on the wing."
> Try: "Scan for open teammates before rising to shoot."

### Positioning
Individual player position on offense or defense.

**Example feedback:**
> "Help defender was out of position, leaving the lane open."
> Try: "Stay in help position until the ball crosses the free-throw line."

### Shot Selection
Quality of shot attempts - timing, location, and contest level.

**Example feedback:**
> "Early shot clock three-pointer with no offensive rebounds nearby."
> Try: "Work for a higher-percentage look or get bodies to the glass."

### Ball Movement
How the ball is being passed and handled.

**Example feedback:**
> "Ball stuck on one side with no reversal."
> Try: "Swing the ball to shift the defense and create openings."

### Transition
Fast break opportunities and getting back on defense.

**Example feedback:**
> "Pushed in transition but settled for a contested mid-range."
> Try: "Attack the rim or kick to the trailing shooter."

---

## Privacy & Data

- Videos are stored securely in MinIO object storage
- Analysis data is stored in PostgreSQL
- No data is shared with third parties
- Videos can be deleted at any time via the API

## Getting Help

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **MinIO Console**: http://localhost:9001
