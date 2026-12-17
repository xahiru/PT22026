# Homework 6 - Frontend
# Nginx serves the static interface and reverse-proxies /api/ to the backend.
FROM nginx:alpine

LABEL maintainer="Ossama Abouaazza" \
      project="Week 15 - Homework 6 Book Management Frontend" \
      description="Nginx frontend and API reverse proxy for Shelfwise"

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY site/ /usr/share/nginx/html/

EXPOSE 80

HEALTHCHECK --interval=20s --timeout=5s --start-period=10s --retries=5 \
  CMD wget --quiet --tries=1 --spider http://127.0.0.1/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
