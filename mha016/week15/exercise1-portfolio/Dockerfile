# Exercise 1 - Personal portfolio website served by Nginx
FROM nginx:1.27-alpine

LABEL org.opencontainers.image.title="mha016-portfolio" \
      org.opencontainers.image.description="Personal portfolio website of Mhania Hatim" \
      org.opencontainers.image.authors="Mhania Hatim (20243120016)"

# Replace the default Nginx site with a small tuned configuration.
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Static website source code.
COPY site/ /usr/share/nginx/html/

EXPOSE 80

# The container is healthy when Nginx can serve the home page.
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
