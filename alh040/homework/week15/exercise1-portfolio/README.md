# Exercise 1 - Containerize a Personal Portfolio Website

Student: NEHAL_20243120040

A static portfolio website (Home, About, Projects, Contact) written in HTML, CSS and
JavaScript, served by **Nginx** inside a Docker container.

## Files

| File | Purpose |
|------|---------|
| `site/index.html` | Page structure (Home, About, Projects, Contact sections) |
| `site/style.css` | Styling |
| `site/script.js` | Active menu highlighting, contact form message, footer year |
| `Dockerfile` | Builds an image from `nginx:alpine` and copies the site into it |

## Commands

```bash
# Build the image
docker build -t portfolio-nginx .

# Run the container, mapping host port 8080 to container port 80
docker run -d --name portfolio -p 8080:80 portfolio-nginx

# List running containers
docker ps

# Open the website
#   http://localhost:8080

# Stop and remove the container
docker stop portfolio
docker rm portfolio

# Rebuild and restart the application
docker build -t portfolio-nginx .
docker run -d --name portfolio -p 8080:80 portfolio-nginx
```

## Screenshots

See the `screenshots/` folder.
