# =============================================================================
# TechPulse AI — Local Development Setup Script (Windows PowerShell)
# =============================================================================
$ErrorActionPreference = "Stop"

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  TechPulse AI — Development Setup" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $ProjectRoot

# Step 1: Check prerequisites
Write-Host "[1/7] Checking prerequisites..." -ForegroundColor Yellow
python --version
node --version
npm --version

# Step 2: Create .env
Write-Host "[2/7] Setting up environment..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "  Created .env — EDIT IT and add your ANTHROPIC_API_KEY" -ForegroundColor Red
} else {
    Write-Host "  .env already exists"
}

# Step 3: Start infrastructure
Write-Host "[3/7] Starting infrastructure..." -ForegroundColor Yellow
docker compose up -d postgres redis minio
Start-Sleep -Seconds 5

# Step 4: Setup backend
Write-Host "[4/7] Setting up backend..." -ForegroundColor Yellow
Set-Location backend
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
& .venv\Scripts\Activate.ps1
pip install -e ".[dev]" -q
Set-Location $ProjectRoot

# Step 5: Setup database
Write-Host "[5/7] Setting up database..." -ForegroundColor Yellow
Set-Location backend
& .venv\Scripts\Activate.ps1
python -c @"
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
"@
python -m scripts.seed
Set-Location $ProjectRoot

# Step 6: Setup frontend
Write-Host "[6/7] Setting up frontend..." -ForegroundColor Yellow
Set-Location frontend
npm install
Set-Location $ProjectRoot

# Step 7: Done
Write-Host ""
Write-Host "[7/7] Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "How to run:" -ForegroundColor Cyan
Write-Host "  Terminal 1: cd backend; .venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --port 8000"
Write-Host "  Terminal 2: cd backend; .venv\Scripts\Activate.ps1; arq app.workers.tasks.WorkerSettings"
Write-Host "  Terminal 3: cd frontend; npm run dev"
Write-Host ""
Write-Host "  Login: admin@fortressnetguard.com / admin123" -ForegroundColor Yellow
