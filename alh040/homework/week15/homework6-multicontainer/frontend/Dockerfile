# Homework 6 - Frontend: static HTML/CSS/JS served by Nginx, /api proxied to the backend
FROM nginx:alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html style.css app.js /usr/share/nginx/html/

EXPOSE 80
