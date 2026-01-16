# AI Basketball Coach - Usage Guidelines

## Getting Started

### 1. Access the Application

Open your browser and navigate to:
- **Web App**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs

### 2. Upload Your Game Footage

From the home page, click **"Upload Your Game Film"** or navigate to `/upload`.

## Video Requirements

### Supported Formats
- MP4 (recommended)
- MOV (QuickTime)

### Specifications
| Requirement | Value |
|-------------|-------|
| Maximum duration | 10 minutes |
| Maximum file size | 500MB |
| Minimum duration | 5 seconds |

### Tips for Best Results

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

## Understanding Your Analysis

### Analysis Process

When you upload a video, the system processes it through several stages:

1. **Uploading** - Video transfers to storage
2. **Processing** - Metadata extraction and validation
3. **Extracting Frames** - Video segmented into 10-second chunks
4. **Analyzing Vision** - AI examines player positions and movements
5. **Generating Feedback** - Basketball coaching insights created
6. **Generating Summary** - Overall game summary produced

### Timeline View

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

### Feedback Cards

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

### Summary Report

After analysis completes, view the Summary tab for:

**Stats Overview**
- Total possessions analyzed
- Number of positive observations
- Number of improvement suggestions

**3 Strengths**
What you did well during the game

**3 Areas to Improve**
Priority items to work on in practice

**Focus for Next Game**
One specific thing to concentrate on

## Best Practices

### For Players

1. **Record regularly** - Upload footage from each game to track progress
2. **Focus on one thing** - Use the "Focus for Next Game" as your priority
3. **Review with video** - Click timestamps to see exactly what the AI is referring to
4. **Track patterns** - Notice if the same feedback appears across multiple games

### For Coaches

1. **Share specific moments** - Use timestamps to reference plays in team meetings
2. **Prioritize feedback** - Focus on high-confidence observations
3. **Balance positive/negative** - Use strengths to reinforce good habits

### For Teams

1. **Analyze different players** - Each player can upload their perspective
2. **Compare feedback** - Look for common team-wide improvement areas
3. **Track progress** - Re-upload similar game situations to measure improvement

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

### Playback Issues

**Video won't play**
- Try a different browser (Chrome recommended)
- Check that video format is supported
- Clear browser cache

**Timeline not syncing**
- Click directly on the timeline to resync
- Refresh the page if issues persist

## API Usage

For developers integrating with the API:

### Upload Video
```bash
curl -X POST "http://localhost:8000/api/videos/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_video.mp4"
```

### Start Analysis
```bash
curl -X POST "http://localhost:8000/api/analysis/start/{video_id}"
```

### Get Results
```bash
curl "http://localhost:8000/api/analysis/{analysis_id}"
```

### Get Summary
```bash
curl "http://localhost:8000/api/analysis/{analysis_id}/summary"
```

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

## Privacy & Data

- Videos are stored securely in MinIO object storage
- Analysis data is stored in PostgreSQL
- No data is shared with third parties
- Videos can be deleted at any time via the API

## Getting Help

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **MinIO Console**: http://localhost:9001
