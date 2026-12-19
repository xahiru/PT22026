# PHP with the Apache web server already included
FROM php:8.3-apache

# Add the driver PHP needs to talk to MySQL
RUN docker-php-ext-install pdo_mysql

# Copy the application into Apache's web folder
COPY app/ /var/www/html/

EXPOSE 80
