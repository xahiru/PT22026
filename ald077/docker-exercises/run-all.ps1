Set-Location $PSScriptRoot
docker info *> $null
if ($LASTEXITCODE -ne 0) { Write-Host "Docker is not running. Start Docker Desktop first."; exit 1 }

docker build -t portfolio ex1-portfolio
docker rm -f portfolio 2>$null
docker run -d --name portfolio -p 8081:80 portfolio

docker build -t student-predictor hw5-ml-prediction
docker rm -f student-predictor 2>$null
docker run -d --name student-predictor -p 5000:5000 student-predictor

foreach ($dir in "ex2-wordpress", "ex3-student-management", "hw6-task-manager") {
    docker compose -f "$dir/docker-compose.yml" up -d --build
}
docker ps
