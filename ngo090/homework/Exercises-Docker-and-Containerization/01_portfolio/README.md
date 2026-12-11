# Personal Portfolio Website

This folder contains Exercise 1: a personal portfolio website containerized with Docker and served by Nginx.

<p align="center">
  <img src="screenshoots/img2.png" alt="Screenshot" width="600">
</p>

## Folder structure

```text
01_portfolio/
├── html/          HTML pages
├── css/           CSS stylesheets
├── js/            JavaScript files
├── images/        Images and icons
├── fonts/         Font files
├── data/          Project data
├── docs/          CV and documents
├── scss/          SCSS source files
└── container/     Dockerfile and Docker notes
```

## Run with Docker

Open PowerShell in this folder:

```powershell
cd C:\Users\www\Desktop\portfolio\01_portfolio

# Build the image using the Dockerfile in container/
docker build -f container/Dockerfile -t portfolio-site .

# Start Nginx and map host port 8080 to container port 80
docker run -d --name portfolio-container -p 8080:80 portfolio-site

# Confirm that the container is running
docker ps
```

Open the website at <http://localhost:8080>.

## Stop, remove, and rebuild

```powershell
docker stop portfolio-container
docker rm portfolio-container

docker build -f container/Dockerfile -t portfolio-site .
docker run -d --name portfolio-container -p 8080:80 portfolio-site
```

To force-remove the old container before restarting:

```powershell
docker rm -f portfolio-container
```
