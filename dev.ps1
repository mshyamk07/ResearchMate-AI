#!/usr/bin/env pwsh
Write-Host "Starting ResearchMate AI dev environment..."

# Activate virtualenv and start backend in a new PowerShell window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& '.\\.venv\\Scripts\\Activate.ps1'; uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000"

# Start frontend dev server in a new PowerShell window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev"

Write-Host "Launched backend and frontend in separate PowerShell windows."
