# Exercise 1 - Containerize a Personal Portfolio Website

Static website (HTML, CSS, JavaScript) with Home, About, Projects and Contact sections, served by Nginx inside a Docker container.

## Files
| File | Purpose |
|---|---|
| `website/index.html`, `style.css`, `script.js` | The portfolio website |
| `Dockerfile` | Based on `nginx:1.27-alpine`, copies `website/` into Nginx's web root |
| `.dockerignore` | Keeps screenshots and docs out of the image |

## Requirements checklist
- [x] Website with Home, About, Projects and Contact sections
- [x] Dockerfile that containerizes the website
- [x] Nginx image used to serve the site
- [x] Docker image built
- [x] Application running in a container
- [x] Container port (80) mapped to a host port (8081)
- [x] Website verified in a browser

## How to run (PowerShell, from this folder)
```
docker build -t portfolio:1.0 .
docker run -d --name portfolio -p 8081:80 portfolio:1.0
```
Open http://localhost:8081

## Tasks
```
docker ps                         # list running containers
docker logs portfolio             # Nginx access log
docker stop portfolio             # stop
docker rm portfolio               # remove
# edit website/index.html (footer "Version 1.0" -> "Version 1.1"), then rebuild and restart:
docker build -t portfolio:1.1 .
docker run -d --name portfolio -p 8081:80 portfolio:1.1
```

## Screenshots (in `screenshots/`)
| File | Shows |
|---|---|
| `ex1-01-build.png` | `docker build` output |
| `ex1-02-run-and-ps.png` | `docker run` and `docker ps` with port 8081->80 |
| `ex1-03-website-home.png` | Website in the browser, URL `localhost:8081` visible |
| `ex1-04-website-sections.png` | About, Projects and Contact sections |
| `ex1-05-stop-remove.png` | `docker stop`, `docker rm`, `docker ps -a` |
| `ex1-06-rebuild.png` | Rebuild as 1.1 and run again |
| `ex1-07-website-v1.1.png` | Browser footer shows "Version 1.1" |
