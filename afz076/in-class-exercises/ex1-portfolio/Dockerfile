# Serve the static portfolio with Nginx
FROM nginx:alpine

# Copy the website into Nginx's default web root
COPY index.html style.css script.js /usr/share/nginx/html/

# Nginx listens on port 80 inside the container
EXPOSE 80
