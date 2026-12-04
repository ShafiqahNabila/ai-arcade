$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

python -c "import sys; assert sys.version_info >= (3, 11), 'Python 3.11+ needed'"

foreach ($service in "gateway", "mystery", "kitchen", "quiz") {
    Write-Host "== $service: own virtual environment =="
    python -m venv "$service\.venv"
    & "$service\.venv\Scripts\python.exe" -m pip install --upgrade pip
    & "$service\.venv\Scripts\pip.exe" install -r "$service\requirements.txt"
}

Write-Host "== web =="
Push-Location web; npm install; Pop-Location

if (-not (Test-Path .env)) { Copy-Item .env.example .env; Write-Host "Created .env from .env.example. Fill it in." }
docker compose up -d db redis mailpit
Write-Host "Setup done. Next: scripts\start.ps1"
