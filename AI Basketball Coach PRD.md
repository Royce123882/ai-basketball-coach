# Product Requirements Document (PRD)

## Product Name
Generative AI Basketball Coach – **Game Film Explainer (Option C MVP)**

## Overview
This product is a Generative AI–powered basketball coaching application focused on **game film understanding and explanation**. The MVP (Option C) helps players upload game footage and receive **clear, structured, coach-like feedback** on decision-making, positioning, shot selection, and team concepts.

The long-term vision expands into:
- Option A: AI Shooting Coach (form + drills)
- Option B: Personalized Training Planner

But **Option C is the foundation**, because game understanding unlocks smarter training and shooting work later.

---

## Problem Statement
Most amateur and semi-competitive basketball players:
- Watch their own game footage but **don’t know what to look for**
- Receive feedback like “bad shot” or “poor defense” without explanation
- Struggle to translate film into **actionable improvement**

Coaches are scarce, expensive, and inconsistent. Players want **on-demand, explainable, non-judgmental feedback** that helps them learn *why* a possession succeeded or failed.

---

## Goals & Success Metrics

### Primary Goals
1. Help players understand *why* plays succeed or fail
2. Translate game film into **clear improvement actions**
3. Provide feedback that feels like a knowledgeable assistant coach

### Success Metrics (MVP)
- Users upload at least 3 videos within first 7 days
- ≥70% of users say feedback is “clear and actionable”
- ≥50% return to upload another game

---

## Target Users

### Primary User
- Amateur / recreational basketball players
- Competitive pickup, school, or league players
- Age: 16–40
- Already record games on phone / GoPro

### Secondary User (Later)
- Coaches reviewing player footage
- Trainers using AI as assistant analyst

---

## User Stories (MVP)

1. As a player, I want to upload game footage and understand what I did wrong.
2. As a player, I want explanations in simple basketball language, not analytics jargon.
3. As a player, I want to know what I should do *instead* next time.
4. As a player, I want feedback without being overwhelmed.

---

## Core Features (Option C MVP)

### 1. Video Upload & Selection
- Upload game footage (full game or clips)
- Supported formats: MP4, MOV
- Max length (MVP): 5–10 minutes per upload

### 2. Possession-Level Analysis
AI breaks footage into:
- Offense possessions
- Defense possessions
- Transitions

Each possession includes:
- What happened
- Why it worked or failed
- Player’s role in the possession

### 3. AI Basketball Reasoning Engine
The AI should:
- Identify common basketball concepts:
  - Shot selection
  - Spacing
  - Help defense
  - Ball movement
  - Defensive positioning
- Avoid pretending certainty when unclear
- Use probabilistic language (“likely”, “appears”, “suggests”)

### 4. Explainable Feedback (Critical)
Every feedback item must include:
1. **Observation** – What happened
2. **Reason** – Why it mattered
3. **Alternative** – What to do instead

Example:
> Observation: You drove into 3 defenders.
> Reason: Weak-side help was already set.
> Alternative: Kick out to the corner shooter.

### 5. Highlighted Moments
- AI surfaces key timestamps:
  - Poor decisions
  - Good decisions (positive reinforcement)
- Click timestamp → jump to video moment

### 6. Summary Report
After analysis, AI produces:
- 3 things done well
- 3 priority improvements
- 1 focus for next game

---

## Non-Goals (MVP)

- No real-time coaching
- No biometric accuracy guarantees
- No advanced shot tracking
- No automated referee judgments

---

## UX Principles

- **Coach-like, not judgmental**
- Fewer insights, higher quality
- Plain English basketball language
- Visual timestamps > long text

---

## System Architecture (High Level)

### High-Level Architecture

```
Client (Web / Mobile)
│
├─ Video upload
├─ Timeline + highlights
├─ Chat-style explanations
│
Backend API (FastAPI)
│
├─ Video ingestion & chunking
├─ Frame sampling & timestamps
├─ Prompt orchestration
├─ Confidence scoring
│
AI Layer (Multimodal + Text)
│
├─ Video understanding model
├─ Basketball reasoning model
│
Data Layer
│
├─ Object storage (videos)
├─ Relational DB (metadata)
├─ Vector DB (future memory)
```

---

## Technical Stack (Free & Open-Source Only)

This product explicitly uses **free and open-source technologies** to avoid vendor lock-in, reduce cost, and ensure long-term maintainability. Proprietary or paid managed services are **out of scope** for the MVP.

---

### Frontend
- **Framework**: Next.js (React) – open source (MIT)
- **Styling**: Tailwind CSS – open source (MIT)
- **Video Playback**: Native HTML5 video element
- **State Management**: React state or Zustand (MIT)

**Rationale**: Mature OSS ecosystem, strong community support, zero licensing cost.

---

### Backend
- **API Framework**: FastAPI (Python) – open source (MIT)
- **ASGI Server**: Uvicorn – open source
- **Background Jobs**: Celery or FastAPI background tasks – open source

**Responsibilities**:
- Video ingestion and validation
- Video chunking (5–10s segments)
- Frame sampling (1–2 FPS)
- Prompt orchestration
- Confidence filtering

---

### Video Processing
- **FFmpeg** – open source (LGPL/GPL)
  - Video slicing
  - Frame extraction
- **OpenCV (Python)** – open source (Apache 2.0)
  - Basic frame handling

---

### Data & Storage
- **Object Storage**:
  - Self-hosted **MinIO** (S3-compatible, open source)
- **Relational Database**:
  - **PostgreSQL** – open source
  - Stores users, videos, timestamps, feedback
- **ORM**:
  - SQLAlchemy – open source

---

### Vector & Memory (Future, OSS)
- **Vector Database**:
  - FAISS (Meta, open source)
  - OR Qdrant (Apache 2.0)

Used for:
- Player tendencies
- Repeated mistakes
- Long-term improvement tracking

---

## Model Selection (Open / Open-Weights Focus)


### Design Principle
Separate **perception (seeing)** from **reasoning (thinking)** to improve reliability, explainability, and controllability.

---

### Video Understanding Model (Multimodal)

- **Primary Model**: LLaVA (open-source multimodal model)
- **Alternatives**:
  - OpenCLIP + video frame captioning
  - InternVideo (research-grade, optional)

**Role**:
- Describe what is happening in video segments
- Identify actions, spacing, transitions
- Explicitly express uncertainty when visual confidence is low

**Output**:
- Natural language description of the possession
- Confidence score (0–1)

---


### Basketball Reasoning & Coaching Model

- **Primary Model**: LLaMA 3 (8B or 70B, open weights)
- **Alternatives**:
  - Mistral / Mixtral
  - Qwen

**Role**:
- Translate observations into basketball concepts
- Generate structured, explainable feedback
- Avoid hallucinations and absolutes

**Output Structure**:
1. Observation
2. Reason
3. Alternative

---


## Prompt Orchestration Flow

```
Video Segment
│
├─ GPT-4o (Vision)
│   └─ Describe play + uncertainty allowed
│
├─ Confidence Filter
│   └─ If confidence < threshold → reduce insight count
│
├─ GPT-4.1 (Reasoning)
│   └─ Apply basketball logic
│
└─ Structured Feedback Output
    ├─ Observation
    ├─ Reason
    ├─ Alternative
```

---

## Hallucination & Confidence Controls

- Force probabilistic language (e.g. "appears", "likely")
- Require confidence score per insight
- Limit to max 3 insights per possession
- Explicitly state uncertainty when visibility is low
- Prefer "no insight" over speculative feedback

---


## What Is Explicitly Out of Scope (MVP)

- Pose estimation
- Player biometric analysis
- Real-time coaching
- Advanced shot tracking
- Wearable integrations

These are future enhancements, not MVP requirements.

---

## Prompting Strategy (Core IP)


### System Prompt (Simplified)
"You are a basketball assistant coach analyzing amateur game footage. Your job is to explain decisions clearly and practically. Avoid generic advice. Focus on decision-making and positioning."

### Constraints
- Max 3 insights per possession
- Always provide alternatives
- Avoid absolutes (never/always)

---

## Edge Cases & Limitations

- Camera angle may be poor
- Player identification may be ambiguous
- Team context may be incomplete

AI should explicitly say when confidence is low.

---

## Future Extensions: Option A & Option B (Planned)

This section defines the **features, technical requirements, and development dependencies** for expanding the product beyond Option C (Game Film Explainer) into Option A (Shooting Coach) and Option B (Personalized Training Planner).

These options are **not part of the MVP**, but the MVP must be built to support them without architectural rewrites.

---

## Option A – AI Shooting Coach

### User Value
Help players improve shooting consistency by identifying **repeatable form issues**, **miss patterns**, and **targeted drills**, using both video and historical context.

---

### Core Features (Option A)

1. **Shooting Clip Upload**
   - Short clips (5–30 seconds)
   - Static or semi-static camera
   - Focused on shooting reps

2. **Form & Motion Observation (Qualitative)**
   - Elbow alignment
   - Release timing
   - Balance and follow-through
   - Shot consistency across reps

> Note: Feedback is qualitative and explanatory, not biomechanically precise.

3. **Miss Pattern Analysis (Over Time)**
   - Left / right misses
   - Short / long misses
   - Fatigue-related degradation

4. **Drill Recommendation Engine**
   - One primary drill per issue
   - Clear setup instructions
   - Daily / weekly rep guidance

5. **Simple Coaching Cues**
   - Max 5 words per cue
   - Example: “Elbow under ball”

---

### Technical Requirements (Option A)

#### Video Processing
- Higher frame sampling (2–4 FPS)
- Shorter clip segmentation
- Consistent camera angle detection (heuristic)

#### Models
- **Multimodal**: LLaVA (focused on form description)
- **Reasoning**: LLaMA 3 / Mistral (pattern recognition over sessions)

#### Data Storage
- Shot session metadata
- Aggregated miss patterns
- Drill effectiveness history

---

### Development Dependencies (Option A)

- Option C video ingestion pipeline
- Long-term memory (Vector DB)
- Player identity consistency
- Historical trend analysis

---

## Option B – Personalized Training Planner

### User Value
Provide players with **structured, adaptive training plans** based on game film insights, shooting tendencies, role, and availability.

---

### Core Features (Option B)

1. **Player Profile & Goals**
   - Position (PG / Wing / Big)
   - Skill level
   - Goals (shooting, defense, conditioning)

2. **Weekly Training Plan Generation**
   - Skill workouts
   - Shooting sessions
   - Conditioning
   - Rest days

3. **Plan Adaptation Over Time**
   - Adjusts based on:
     - Game film insights (Option C)
     - Shooting trends (Option A)
     - User adherence

4. **Drill Library Integration**
   - Text + optional diagrams
   - Progressive difficulty

5. **Focus Themes**
   - “Shot selection week”
   - “Off-ball movement focus”

---

### Technical Requirements (Option B)

#### Reasoning & Planning
- Text-only reasoning model (LLaMA 3 / Mixtral)
- Rule-based constraints (time, fatigue, recovery)

#### Memory & State
- Long-term player memory
- Training adherence tracking
- Historical plan effectiveness

---

### Development Dependencies (Option B)

- Option C possession summaries
- Option A shooting trends (optional but additive)
- Vector DB for long-term memory
- Stable user identity & profiles

---

## Cross-Option Design Principles

- **Single Player Memory** shared across A, B, C
- **Explainability-first**: always explain *why* a drill or plan exists
- **Progressive Disclosure**: do not overwhelm users
- **Human-Coach Mental Model**: assistant, not authority

---

## Phased Rollout Plan

| Phase | Scope |
|------|------|
| Phase 1 | Option C – Game Film Explainer (MVP) |
| Phase 2 | Option A – Shooting Coach (Beta) |
| Phase 3 | Option B – Training Planner (GA) |

---



| Risk | Mitigation |
|-----|-----------|
| Overwhelming feedback | Limit insights |
| Hallucinated analysis | Confidence thresholds |
| User distrust | Explain reasoning |

---

## MVP Definition of Done

- User uploads video
- AI analyzes and highlights possessions
- User receives clear explanations
- User understands at least 1 concrete improvement

---

## Deployment & Orchestration

### Containerization Strategy

The system will use **Docker and Docker Compose** as the primary deployment and orchestration mechanism for the MVP and early production stages.

Docker Compose is chosen to:
- Keep the stack fully open source
- Enable simple local development and testing
- Support single-node production deployments
- Allow self-hosting by teams, schools, and clubs
- Avoid premature complexity (e.g., Kubernetes)

---

### Services (Docker Compose)

The following services will be defined in `docker-compose.yml`:

1. **frontend**
   - Next.js application
   - Serves UI, video playback, and analysis results
   - Communicates only with backend API

2. **api**
   - FastAPI backend
   - Handles authentication, uploads, metadata, and orchestration
   - No direct GPU dependency

3. **worker**
   - Background processing service (Celery or async workers)
   - Responsible for:
     - Video chunking
     - Frame extraction (FFmpeg / OpenCV)
     - Submitting inference jobs

4. **inference**
   - Hosts open / open-weights models
   - Multimodal perception (e.g. LLaVA)
   - Text-based reasoning (e.g. LLaMA 3, Mistral)
   - GPU-enabled container when available

5. **postgres**
   - PostgreSQL database
   - Stores user data, video metadata, timestamps, and feedback

6. **minio**
   - Object storage for videos and extracted frames
   - S3-compatible, self-hosted, open source

7. **vector-db (future)**
   - FAISS or Qdrant
   - Stores long-term player tendencies and memory

---

### GPU Support

Docker Compose will be configured to support GPU-enabled containers for the `inference` service using standard Docker GPU runtime support. GPU usage is optional for MVP and can be enabled when available.

---

### Environment Separation

- **Local Development**: Single `docker-compose.yml`
- **Production**: Extended compose file with resource limits and persistent volumes

---

### Non-Goals (Deployment)

- Kubernetes orchestration
- Multi-region deployments
- Automatic horizontal scaling

These are explicitly out of scope for the MVP.

---

## Product Philosophy

This product is not trying to replace coaches.

It exists to:
- Make players smarter
- Help them *see* the game
- Turn film into learning
