$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$Root = (Get-Location).Path
New-Item -ItemType Directory -Force logs | Out-Null

function Start-Service($name, $port) {
    $env:SERVICE_NAME = $name
    $env:PYTHONPATH = "$Root\shared;$Root\harness"
    Start-Process -WorkingDirectory "$Root\$name" -FilePath "$Root\$name\.venv\Scripts\uvicorn.exe" `
        -ArgumentList "main:app", "--host", "127.0.0.1", "--port", $port `
        -RedirectStandardOutput "$Root\logs\$name.log" -RedirectStandardError "$Root\logs\$name.err.log" -WindowStyle Hidden
    Write-Host "$name on 127.0.0.1:$port"
}

docker compose up -d db redis mailpit
Start-Service mystery 8301
Start-Service kitchen 8302
Start-Service quiz 8303
Start-Service gateway 8300
$env:GATEWAY_URL = "http://127.0.0.1:8300"
Start-Process -WorkingDirectory "$Root\web" -FilePath "npm.cmd" -ArgumentList "run", "dev" -WindowStyle Hidden
Write-Host "web on http://localhost:3100   mail on http://localhost:8025"
