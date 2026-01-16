# AI Basketball Coach - Game Film Explainer

Upload your basketball game footage and receive structured, coach-like feedback on decision-making, positioning, and shot selection.

## Features

- **Video Upload**: Upload MP4/MOV game footage up to 10 minutes
- **AI Analysis**: GPT-4o Vision analyzes player movements and ball handling
- **Structured Feedback**: Each possession gets observation, reason, and alternative suggestions
- **Interactive Timeline**: Click possessions to jump to specific moments in the video
- **Game Summary**: 3 strengths, 3 improvements, and 1 focus area for your next game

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
- API Docs: http://localhost:8000/docs
- MinIO Console: http://localhost:9001 (minioadmin/minioadmin123)

## How It Works

1. **Upload**: Video is uploaded to MinIO storage
2. **Processing**: FFmpeg extracts frames at 1 FPS
3. **Vision Analysis**: GPT-4o analyzes frame sequences
4. **Reasoning**: GPT-4.1 generates basketball feedback
5. **Summary**: AI creates strengths/improvements report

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

## License

MIT
