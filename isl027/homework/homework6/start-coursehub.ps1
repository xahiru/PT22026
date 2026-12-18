$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

Write-Host "`nStarting CourseHub Docker services..."

docker compose up -d --build --wait --wait-timeout 120

if ($LASTEXITCODE -ne 0) {
    throw "Docker Compose startup failed."
}

Write-Host "`nChecking application health..."

$health = Invoke-RestMethod `
    -Uri "http://127.0.0.1:8086/health" `
    -TimeoutSec 15

if ($health.status -ne "healthy") {
    throw "CourseHub health verification failed."
}

Write-Host "Backend and database are healthy."

Write-Host "Opening CourseHub in browser..."

Start-Process "http://127.0.0.1:8086"

Write-Host "`nCOURSEHUB STARTED SUCCESSFULLY."
