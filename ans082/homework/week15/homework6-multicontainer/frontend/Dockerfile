# Frontend image: static HTML/CSS/JS served by Nginx.
FROM nginx:1.27-alpine

# The official nginx image runs "envsubst" on every *.template file in
# NGINX_ENVSUBST_TEMPLATE_DIR when the container starts and writes the result to
# NGINX_ENVSUBST_OUTPUT_DIR. We use that to create /usr/share/nginx/html/config.js
# from the API_BASE_URL environment variable (set in docker-compose.yml).
ENV NGINX_ENVSUBST_TEMPLATE_DIR=/usr/share/nginx/templates \
    NGINX_ENVSUBST_OUTPUT_DIR=/usr/share/nginx/html \
    API_BASE_URL=http://localhost:8086

COPY nginx/default.conf /etc/nginx/conf.d/default.conf
COPY src/ /usr/share/nginx/html/
COPY templates/config.js.template /usr/share/nginx/templates/config.js.template

EXPOSE 80

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD wget -qO- http://127.0.0.1/ >/dev/null 2>&1 || exit 1
