# TechPulse AI

**Autonomous Technology Intelligence Platform** by Fortress NetGuard

TechPulse AI continuously monitors technological breakthroughs across AI, cybersecurity, robotics, quantum computing, and emerging fields — then automatically transforms raw signals into polished, publish-ready content including blog articles, executive summaries, LinkedIn posts, YouTube video packages, and research briefs.

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 22+
- PostgreSQL 16+ (with pgvector)
- Redis 7+
- ffmpeg (for audio/video processing)

### Local Development

1. **Clone and setup backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e ".[dev]"
```

2. **Setup database:**
```bash
# Start PostgreSQL and Redis (or use docker-compose for infra only)
docker compose up postgres redis minio -d

# Run migrations
cd backend
alembic upgrade head
```

3. **Configure environment:**
```bash
cp backend/.env.example backend/.env
# Edit .env with your API keys and settings
```

4. **Start backend:**
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

5. **Start worker (separate terminal):**
```bash
cd backend
arq app.workers.tasks.WorkerSettings
```

6. **Start frontend:**
```bash
cd frontend
npm install
npm run dev
```

7. **Access the app:**
- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- MinIO console: http://localhost:9001

### Docker (Full Stack)
```bash
cp .env.example .env
docker compose up --build
```

## Architecture

```
Frontend (Next.js) → API Gateway (FastAPI) → Services → Workers
                                                 ↓
                                    PostgreSQL / Redis / S3
```

See [PRODUCT_BLUEPRINT.md](./PRODUCT_BLUEPRINT.md) for full architecture documentation.

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/routes/       # API endpoints
│   │   ├── core/             # Config, security, database
│   │   ├── models/           # SQLAlchemy data models
│   │   ├── schemas/          # Pydantic request/response models
│   │   ├── services/         # Business logic
│   │   │   ├── ingestion/    # Content extraction
│   │   │   ├── analysis/     # Intelligence analysis
│   │   │   ├── generation/   # Content generation
│   │   │   ├── research/     # Autonomous monitoring
│   │   │   ├── video/        # Video pipeline
│   │   │   ├── alerts/       # Notifications
│   │   │   └── publishing/   # Export & publish
│   │   ├── workers/          # Background tasks
│   │   ├── prompts/          # Editable LLM prompts
│   │   └── templates/        # Content templates
│   └── alembic/              # Database migrations
├── frontend/
│   └── src/
│       ├── app/              # Next.js pages
│       ├── components/       # React components
│       ├── lib/              # Utilities
│       └── types/            # TypeScript types
├── infrastructure/
│   ├── docker/               # Dockerfiles
│   └── k8s/                  # Kubernetes manifests (Phase 2)
└── docker-compose.yml
```

## License

Proprietary — Fortress NetGuard. All rights reserved.
