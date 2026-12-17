# PHP + Apache image for the Student Management System
FROM php:8.2-apache

# PDO MySQL driver so PHP can talk to the MySQL container
RUN docker-php-ext-install pdo pdo_mysql

# Copy the application into Apache's web root
COPY app/ /var/www/html/

EXPOSE 80
