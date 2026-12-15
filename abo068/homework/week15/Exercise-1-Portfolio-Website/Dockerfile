# Exercise 1 - Personal portfolio served by Nginx
FROM nginx:alpine

LABEL maintainer="Ossama Abouaazza" \
      project="Week 15 - Exercise 1 Portfolio" \
      description="Static HTML/CSS/JavaScript portfolio served by Nginx"

# Replace the default virtual host with a small production-minded configuration.
COPY nginx/default.conf /etc/nginx/conf.d/default.conf

# Copy only the static website files into the image.
COPY site/ /usr/share/nginx/html/

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget --quiet --tries=1 --spider http://127.0.0.1/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
