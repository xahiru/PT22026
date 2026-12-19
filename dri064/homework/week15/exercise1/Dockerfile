# Start from the official Nginx web server image (small Alpine Linux version)
FROM nginx:alpine

# Copy our website into the folder Nginx serves by default
COPY site/ /usr/share/nginx/html/

# Document that the container listens on port 80
EXPOSE 80
