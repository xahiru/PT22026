FROM nginx:1.27-alpine

LABEL org.opencontainers.image.title="homework6-task-frontend" \
      org.opencontainers.image.description="Nginx frontend for the multi-container Task Management System" \
      org.opencontainers.image.source="https://github.com/Abudy512/PT22026"

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html styles.css app.js favicon.svg /usr/share/nginx/html/

EXPOSE 80
