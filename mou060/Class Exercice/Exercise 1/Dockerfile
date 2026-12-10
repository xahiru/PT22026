# Use the official Nginx image
FROM nginx:latest

# Copy website files into Nginx's default HTML directory
COPY index.html /usr/share/nginx/html/index.html
COPY style.css /usr/share/nginx/html/style.css
COPY script.js /usr/share/nginx/html/script.js

# Expose port 80
EXPOSE 80

# Nginx is already running by default in the container
# No need for a CMD; the base image starts Nginx automatically