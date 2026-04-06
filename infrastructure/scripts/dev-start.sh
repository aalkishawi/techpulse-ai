#!/bin/bash
# =============================================================================
# TechPulse AI — Quick Start (assumes dev-setup.sh was run already)
# =============================================================================
set -e

PROJECT_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$PROJECT_ROOT"

echo "Starting TechPulse AI..."

# Start infrastructure
echo "  Starting PostgreSQL, Redis, MinIO..."
docker compose up -d postgres redis minio 2>/dev/null || true
sleep 2

# Start backend
echo "  Starting backend API on :8000..."
cd backend
if [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!
cd "$PROJECT_ROOT"

# Start worker
echo "  Starting background worker..."
cd backend
if [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi
arq app.workers.tasks.WorkerSettings &
WORKER_PID=$!
cd "$PROJECT_ROOT"

# Start frontend
echo "  Starting frontend on :3000..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd "$PROJECT_ROOT"

echo ""
echo "TechPulse AI is running!"
echo "  Frontend: http://localhost:3000"
echo "  API:      http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait and cleanup on exit
trap "kill $BACKEND_PID $WORKER_PID $FRONTEND_PID 2>/dev/null; echo 'Stopped.'" EXIT
wait
