# Personal Portfolio Website - Docker Exercise

A modern, responsive personal portfolio website containerized using Docker with Nginx.

## Project Description

This project is a personal portfolio website showcasing the work, skills, and contact information of Ibrahim Mourid, a Software Engineer specializing in Mobile and Full-Stack Development. The website is built with HTML5, CSS3, and Vanilla JavaScript, and deployed inside a Docker container using the official Nginx image.

## Technologies Used

- HTML5
- CSS3
- Vanilla JavaScript
- Nginx
- Docker

## Project Structure

```
portfolio-docker/
├── index.html        # Main HTML file
├── style.css         # Stylesheet
├── script.js         # JavaScript functionality
└── Dockerfile        # Docker configuration
```

## Prerequisites

- Docker installed and running on your machine
- Approximately 100MB of disk space for the Docker image

## Instructions

### Build the Docker Image

Run the following command in the project directory:

```
docker build -t my-portfolio .
```

This will build a Docker image named `my-portfolio` using the Dockerfile in the current directory.

### Run the Container

Start the container and map host port 8080 to container port 80:

```
docker run -d -p 8080:80 --name portfolio my-portfolio
```

The `-d` flag runs the container in detached mode, and `-p 8080:80` maps the ports.

### Access the Website

Open your web browser and visit:

```
http://localhost:8080
```

You should see the personal portfolio website running.

### Inspect Running Containers

To verify the container is running:

```
docker ps
```

This will show the list of running containers, including your portfolio container.

### Stop the Container

To stop the running container:

```
docker stop portfolio
```

### Remove the Container

To remove the stopped container:

```
docker rm portfolio
```

### Rebuild and Restart

To rebuild the image and restart the container:

```
docker build -t my-portfolio .
docker run -d -p 8080:80 --name portfolio my-portfolio
```

## How It Works

The Dockerfile uses the official `nginx:latest` image as the base. It copies the website files (`index.html`, `style.css`, `script.js`) into Nginx's default HTML directory at `/usr/share/nginx/html/`. Nginx automatically serves these files when the container starts, listening on port 80. The host port 8080 is mapped to the container port 80 for access.

## Notes

- The container does not use Docker Compose; it's a single-container setup as required.
- Nginx starts automatically from the base image; no additional startup commands are needed.
- All website functionality runs entirely on the frontend (HTML, CSS, JavaScript).
- No backend, database, or external services are required.