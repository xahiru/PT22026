# Exercise 1 - Portfolio website served by Nginx
FROM nginx:1.27-alpine

# copy the static website into Nginx's default web root
COPY website/ /usr/share/nginx/html/

# Nginx listens on port 80 inside the container
EXPOSE 80

# lets "docker ps" show (healthy) once Nginx answers
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -qO- http://localhost/ > /dev/null || exit 1
