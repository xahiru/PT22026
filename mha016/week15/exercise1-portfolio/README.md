# Exercise 1 - Containerize a Personal Portfolio Website

**Student:** Mhania Hatim (ID: 20243120016)
**Course:** Professional Training - Intermediate Level, Week 15
**Topic:** Docker and containerization

A personal portfolio website built with plain **HTML, CSS and JavaScript**, served by
**Nginx** from a Docker container.

![Home page](screenshots/04-home.png)

## Features

- Single-page portfolio with **Home**, **About**, **Projects** and **Contact** sections.
- Responsive layout with a mobile navigation menu.
- Scroll-based active-navigation highlight and reveal animations.
- Contact form with client-side validation (a static demo - it does not send real email).
- Nginx configuration with gzip compression, static-asset caching and security headers.
- Container health check (`wget` against `/`).

## Project structure

```
exercise1-portfolio/
├── Dockerfile            # Builds the Nginx image
├── nginx.conf            # Nginx site configuration
├── .dockerignore
├── site/                 # Website source code
│   ├── index.html
│   ├── styles.css
│   ├── script.js
│   └── assets/favicon.svg
├── screenshots/          # Running container and website screenshots
└── README.md
```

## Requirements covered

| Requirement | Implementation |
|---|---|
| Simple website with Home, About, Projects, Contact | Sections in `site/index.html` |
| Dockerfile to containerize the website | `Dockerfile` |
| Use an Nginx Docker image | `FROM nginx:1.27-alpine` |
| Build a Docker image | `docker build -t mha016-portfolio:1.0 .` |
| Run the application inside a container | `docker run -d --name portfolio ...` |
| Map container port to host port | `-p 8080:80` |
| Verify access in a browser | `http://localhost:8080` |

## Build and run

Run these commands from this `exercise1-portfolio` folder.

```bash
# 1. Build the image
docker build -t mha016-portfolio:1.0 .

# 2. Run the container and map port 80 to host port 8080
docker run -d --name portfolio -p 8080:80 mha016-portfolio:1.0

# 3. Confirm it is running
docker ps
```

Open <http://localhost:8080> in a browser.

### List running containers

```bash
docker ps
docker ps --filter "name=portfolio"
```

### Stop and remove the container

```bash
docker stop portfolio
docker rm portfolio
# or in a single command:
# docker stop portfolio && docker rm portfolio
```

### Rebuild and restart

```bash
docker build -t mha016-portfolio:1.0 .
docker run -d --name portfolio -p 8080:80 mha016-portfolio:1.0
docker ps --filter "name=portfolio"
```

### Container logs and health

```bash
docker logs portfolio
docker inspect --format '{{.State.Health.Status}}' portfolio
```

## Screenshots

| File | What it shows |
|---|---|
| `screenshots/01-docker-build.png` | `docker build` completing successfully |
| `screenshots/02-docker-run.png` | `docker run` and container start |
| `screenshots/03-docker-ps.png` | `docker ps` showing the running container and port mapping |
| `screenshots/04-home.png` | Home section in the browser |
| `screenshots/05-about.png` | About section |
| `screenshots/06-projects.png` | Projects section |
| `screenshots/07-contact.png` | Contact section |
| `screenshots/08-stop-remove-rebuild.png` | Stop, remove and rebuild/restart commands |
| `screenshots/09-restarted.png` | Website accessible again after rebuilding |

## Notes

- The site has no build step and no external libraries, so the image is small and starts quickly.
- The contact form is a front-end demo only; it validates inputs and shows a confirmation message.
  It deliberately has no backend so the container stays a purely static Nginx deployment.
