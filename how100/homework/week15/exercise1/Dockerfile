# Use the official lightweight Nginx image
FROM nginx:alpine

# Copy website files into the Nginx web directory
COPY index.html /usr/share/nginx/html/index.html
COPY style.css /usr/share/nginx/html/style.css
COPY script.js /usr/share/nginx/html/script.js

# Expose the Nginx web server port
EXPOSE 80