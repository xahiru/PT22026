# Exercise 1 — Personal Portfolio Website with Docker and Nginx

A responsive personal portfolio for **Ossama Abouaazza**, built with plain HTML, CSS, and JavaScript and served from an Nginx container.

## Features

- One-page layout with **Home, About, Projects, and Contact** sections
- Responsive navigation with a mobile menu
- Active-section navigation highlighting
- Accessible keyboard focus styles and skip link
- Client-side contact-form validation with live feedback
- Nginx security headers, gzip, static-asset caching, and a container health check
- No frameworks, no build step, and no external CDN dependencies

## Project layout

```text
Exercise-1-Portfolio-Website/
├── Dockerfile
├── nginx/default.conf
├── site/
│   ├── index.html
│   ├── script.js
│   └── style.css
└── README.md
```

## Build the image

From this directory:

```bash
docker build -t abo068/portfolio:week15 .
```

## Run the container

```bash
docker run -d \
  --name portfolio-week15 \
  -p 8081:80 \
  --restart unless-stopped \
  abo068/portfolio:week15
```

Open <http://localhost:8081>.

## Exercise tasks

```bash
# 1. List running containers
docker ps

# 2. View the container's Nginx access logs
docker logs portfolio-week15

# 3. Check the health status
docker inspect --format="{{json .State.Health}}" portfolio-week15

# 4. Stop and remove the container
docker stop portfolio-week15
docker rm portfolio-week15

# 5. Rebuild the image after changing source files
docker build -t abo068/portfolio:week15 .

# 6. Restart the application
docker run -d --name portfolio-week15 -p 8081:80 abo068/portfolio:week15
```

## What to check in the browser

| Requirement | Where to look |
| --- | --- |
| Home | Top of <http://localhost:8081> |
| About | Navigation → About |
| Projects | Navigation → Projects |
| Contact | Navigation → Contact |
| JavaScript behavior | Open the mobile menu or submit an incomplete contact form |

The contact form is intentionally front-end only in this static exercise. It validates input and displays a confirmation, but it does not send email. A real form service can be connected by replacing the `setTimeout` block in `site/script.js` with a `fetch()` call.

## Screenshots

- [`../screenshots/exercise1/home.png`](../screenshots/exercise1/home.png)
- [`../screenshots/exercise1/about.png`](../screenshots/exercise1/about.png)
- [`../screenshots/exercise1/projects.png`](../screenshots/exercise1/projects.png)
- [`../screenshots/exercise1/contact.png`](../screenshots/exercise1/contact.png)
- [`../screenshots/exercise1/mobile-home.png`](../screenshots/exercise1/mobile-home.png)
- [`../screenshots/terminal/exercise1.png`](../screenshots/terminal/exercise1.png)
