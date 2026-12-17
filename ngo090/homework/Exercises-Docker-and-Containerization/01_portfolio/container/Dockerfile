# Use the small official Nginx image as the web server.
FROM nginx:alpine

# Copy the organized portfolio into Nginx's public directory.
COPY . /usr/share/nginx/html

# Publish the HTML source pages at the web root so localhost:8080 opens index.html.
COPY html/ /usr/share/nginx/html/

# Document the port Nginx listens on inside the container.
EXPOSE 80

# Nginx's default command starts automatically from the base image.
