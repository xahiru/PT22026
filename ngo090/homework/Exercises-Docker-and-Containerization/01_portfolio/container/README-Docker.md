# Run this portfolio with Docker

Open PowerShell in this folder:

```powershell
# Build an image named portfolio-site
docker build -t portfolio-site .

# Run it in the background and map host port 8080 to Nginx port 80
docker run -d --name portfolio-container -p 8080:80 portfolio-site

# List running containers
docker ps

# Open the website
Start-Process http://localhost:8080

# Stop and remove the container
docker stop portfolio-container
docker rm portfolio-container

# Rebuild and start again after making changes
docker build -t portfolio-site .
docker run -d --name portfolio-container -p 8080:80 portfolio-site
```

Useful checks:

```powershell
docker images
docker logs portfolio-container
docker ps -a
```

The website is available at **http://localhost:8080** while the container is running.
