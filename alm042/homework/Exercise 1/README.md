# Exercise 1 - Containerize a Personal Portfolio Website

A responsive personal portfolio website built with HTML, CSS and JavaScript, served by an Nginx container.

## Project structure

```text
Exercise 1/
├── Dockerfile
├── index.html
├── styles.css
├── script.js
├── README.md
└── screenshots/
    ├── docker-ps.png
    ├── website-full.png
    └── website-home.png
```

## Website sections

- **Home** - hero section with an introduction and quick highlights.
- **About** - short bio, technical skills and what the developer works on.
- **Projects** - three project cards (VoiceForge, Student Management System, Task Management System).
- **Contact** - contact details plus a form that opens the visitor's email client.

The layout is responsive and includes a mobile navigation menu.

## Build and run

```bash
docker build -t exercise1-portfolio .
docker run -d --name exercise1-portfolio -p 8081:80 exercise1-portfolio
```

Open <http://localhost:8081> in a browser.

## Dockerfile

The application uses the official `nginx:1.27-alpine` image. The three static files are copied into
Nginx's web root and the container exposes port `80`.

```dockerfile
FROM nginx:1.27-alpine
COPY index.html styles.css script.js /usr/share/nginx/html/
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## Tasks performed

### 1. Build and run the Docker image

```bash
docker build -t exercise1-portfolio .
docker run -d --name exercise1-portfolio -p 8081:80 exercise1-portfolio
```

### 2. List running containers

```bash
docker ps
docker ps --filter name=exercise1-portfolio
```

### 3. Stop and remove the container

```bash
docker stop exercise1-portfolio
docker rm exercise1-portfolio
```

### 4. Rebuild and restart the application

```bash
docker build -t exercise1-portfolio .
docker run -d --name exercise1-portfolio -p 8081:80 exercise1-portfolio
```

## Screenshots

### Website - home page

![Portfolio home page](screenshots/website-home.png)

### Website - full page

![Portfolio full page](screenshots/website-full.png)

### Running container and built image

![Running container in Docker](screenshots/docker-ps.png)

## Notes

- The contact form uses a `mailto:` link, so the site works as a purely static portfolio without a backend.
- The Nginx image serves the site without any additional build step or framework.
