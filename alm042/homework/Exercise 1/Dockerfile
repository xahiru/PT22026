FROM nginx:1.27-alpine

LABEL org.opencontainers.image.title="exercise1-portfolio" \
      org.opencontainers.image.description="Static personal portfolio served by Nginx" \
      org.opencontainers.image.source="https://github.com/Abudy512/PT22026"

COPY index.html styles.css script.js /usr/share/nginx/html/

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
