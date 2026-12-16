FROM nginx:1.27-alpine

# Replace the default nginx site with the SPA + /api reverse-proxy config.
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Static frontend files (vanilla HTML/CSS/JS, no build step, no CDN).
COPY index.html styles.css app.js /usr/share/nginx/html/

EXPOSE 80

# The official image entrypoint runs nginx in the foreground with this command.
CMD ["nginx", "-g", "daemon off;"]
