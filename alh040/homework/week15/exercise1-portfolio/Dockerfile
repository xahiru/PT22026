# Exercise 1 - Personal portfolio website served by Nginx
FROM nginx:alpine

# Copy the static website into Nginx's default web root
COPY site/ /usr/share/nginx/html/

# Nginx listens on port 80 inside the container
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
