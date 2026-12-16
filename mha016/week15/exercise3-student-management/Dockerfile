# Student Management System - PHP 8.2 / Apache application image.
FROM php:8.2-apache

# Enable the MySQL extension used by the PHP application to reach the db service.
RUN docker-php-ext-install mysqli

# Serve the application from Apache's default document root.
COPY src/ /var/www/html/

# Apache listens on port 80 inside the container; Compose publishes it on WEB_PORT.
EXPOSE 80
