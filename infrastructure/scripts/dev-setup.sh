#!/bin/bash
# =============================================================================
# TechPulse AI — Local Development Setup Script
# Run this once to set up your development environment
# =============================================================================
set -e

echo "================================================"
echo "  TechPulse AI — Development Setup"
echo "================================================"
echo ""

PROJECT_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$PROJECT_ROOT"

# --- Step 1: Check prerequisites ---
echo "[1/7] Checking prerequisites..."

command -v python3 >/dev/null 2>&1 || command -v python >/dev/null 2>&1 || { echo "ERROR: Python 3.11+ required"; exit 1; }
command -v node >/dev/null 2>&1 || { echo "ERROR: Node.js 20+ required"; exit 1; }
command -v docker >/dev/null 2>&1 || { echo "WARNING: Docker not found. You'll need to run PostgreSQL, Redis, and MinIO manually."; }

PYTHON=$(command -v python3 || command -v python)
echo "  Python: $($PYTHON --version)"
echo "  Node: $(node --version)"
echo "  npm: $(npm --version)"

# --- Step 2: Create .env if missing ---
echo ""
echo "[2/7] Setting up environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "  Created .env from .env.example"
    echo "  IMPORTANT: Edit .env and add your ANTHROPIC_API_KEY"
else
    echo "  .env already exists, skipping"
fi

# --- Step 3: Start infrastructure ---
echo ""
echo "[3/7] Starting infrastructure (PostgreSQL, Redis, MinIO)..."
if command -v docker >/dev/null 2>&1; then
    docker compose up -d postgres redis minio
    echo "  Waiting for services to be ready..."
    sleep 5
    echo "  Infrastructure started"
else
    echo "  SKIPPED (no Docker). Ensure PostgreSQL, Redis, and MinIO are running."
fi

# --- Step 4: Setup backend ---
echo ""
echo "[4/7] Setting up backend..."
cd backend

if [ ! -d ".venv" ]; then
    $PYTHON -m venv .venv
    echo "  Created Python virtual environment"
fi

# Activate venv
if [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate  # Windows Git Bash
else
    source .venv/bin/activate  # Linux/Mac
fi

pip install -e ".[dev]" --quiet 2>/dev/null || pip install -e . --quiet
echo "  Backend dependencies installed"

# --- Step 5: Setup database ---
echo ""
echo "[5/7] Setting up database..."
# Create tables directly (or use alembic if available)
$PYTHON -c "
import asyncio
from app.core.database import engine, init_db_extensions
from app.models.base import Base
from app.models import *

async def setup():
    await init_db_extensions()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print('  Tables created')

asyncio.run(setup())
" 2>/dev/null || echo "  Database setup will run on first start"

# Seed data
$PYTHON -m scripts.seed 2>/dev/null || echo "  Seed will run separately"

cd "$PROJECT_ROOT"

# --- Step 6: Setup frontend ---
echo ""
echo "[6/7] Setting up frontend..."
cd frontend
npm install --silent 2>/dev/null || npm install
echo "  Frontend dependencies installed"
cd "$PROJECT_ROOT"

# --- Step 7: Print instructions ---
echo ""
echo "[7/7] Setup complete!"
echo ""
echo "================================================"
echo "  How to run TechPulse AI locally:"
echo "================================================"
echo ""
echo "  Terminal 1 — Backend API:"
echo "    cd backend"
echo "    source .venv/Scripts/activate   # or .venv/bin/activate"
echo "    uvicorn app.main:app --reload --port 8000"
echo ""
echo "  Terminal 2 — Background Worker:"
echo "    cd backend"
echo "    source .venv/Scripts/activate"
echo "    arq app.workers.tasks.WorkerSettings"
echo ""
echo "  Terminal 3 — Frontend:"
echo "    cd frontend"
echo "    npm run dev"
echo ""
echo "  Access:"
echo "    Frontend:     http://localhost:3000"
echo "    API Docs:     http://localhost:8000/docs"
echo "    MinIO Console: http://localhost:9001"
echo ""
echo "  Default Login:"
echo "    Email:    admin@fortressnetguard.com"
echo "    Password: admin123"
echo ""
echo "  IMPORTANT: Add your ANTHROPIC_API_KEY to .env"
echo "================================================"
