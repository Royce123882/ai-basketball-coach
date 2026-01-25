# AI Basketball Coach

Your personal AI-powered basketball development platform. Get structured feedback on your game footage and personalized training plans to improve your skills.

## Features

### Game Film Analysis
- **Video Upload**: Upload MP4/MOV game footage up to 10 minutes
- **AI Analysis**: GPT-4o Vision analyzes player movements and ball handling
- **Structured Feedback**: Each possession gets observation, reason, and alternative suggestions
- **Interactive Timeline**: Click possessions to jump to specific moments in the video
- **Game Summary**: 3 strengths, 3 improvements, and 1 focus area for your next game

### AI Training Planner
- **Player Profiles**: Create profiles with position, skill level, and training goals
- **Personalized Plans**: AI generates weekly training schedules tailored to your needs
- **Drill Library**: Curated drills across shooting, ball handling, defense, conditioning, and more
- **Progress Tracking**: Mark drills complete, rate difficulty, and add personal notes
- **Game Integration**: Training plans can incorporate insights from your analyzed game footage
- **Google Docs Export**: Export training plans to Google Docs for easy sharing and printing

## Tech Stack

- **Frontend**: Next.js 14 + Tailwind CSS + Zustand
- **Backend**: FastAPI + SQLAlchemy
- **Storage**: MinIO (videos) + PostgreSQL (metadata)
- **AI**: OpenAI GPT-4o (vision) + GPT-4.1 (reasoning)
- **Infrastructure**: Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenAI API key

### Setup

1. Clone the repository:
```bash
cd ai-basketball-coach
```

2. Copy the environment file and add your OpenAI API key:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. Start all services:
```bash
docker-compose up --build
```

4. Access the application:
- Frontend: http://localhost:3000
- Game Film Analysis: http://localhost:3000/upload
- Training Planner: http://localhost:3000/training
- API Docs: http://localhost:8000/docs
- MinIO Console: http://localhost:9001 (minioadmin/minioadmin123)

## How It Works

### Game Film Analysis
1. **Upload**: Video is uploaded to MinIO storage
2. **Processing**: FFmpeg extracts frames at 1 FPS
3. **Vision Analysis**: GPT-4o analyzes frame sequences
4. **Reasoning**: GPT-4.1 generates basketball feedback
5. **Summary**: AI creates strengths/improvements report

### Training Planner
1. **Create Profile**: Enter your position, skill level, and goals
2. **Generate Plan**: AI creates a weekly training schedule
3. **View Drills**: Each day includes detailed drill instructions with sets, reps, and coaching cues
4. **Track Progress**: Mark drills complete and rate difficulty
5. **Iterate**: Generate new plans as you improve

## Development

### Backend only
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend only
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `POSTGRES_USER` | Database user | basketball |
| `POSTGRES_PASSWORD` | Database password | basketball123 |
| `MINIO_ROOT_USER` | MinIO admin user | minioadmin |
| `MINIO_ROOT_PASSWORD` | MinIO admin password | minioadmin123 |
| `MINIO_PUBLIC_ENDPOINT` | Public MinIO URL for browser access | localhost:9000 |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID (for Docs export) | Optional |
| `GOOGLE_CLIENT_SECRET` | Google OAuth client secret | Optional |
| `GOOGLE_REDIRECT_URI` | OAuth callback URL | http://localhost:8000/api/export/oauth/callback |
| `OAUTH_CALLBACK_BASE_URL` | Frontend URL for OAuth redirects | http://localhost:3000 |

## License

MIT
