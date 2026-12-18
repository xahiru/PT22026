# Exercise 3 - PHP/Apache application image for the Student Management System
FROM php:8.2-apache

# PDO MySQL driver so PHP can talk to the MySQL container
RUN docker-php-ext-install pdo pdo_mysql

# Application source code
COPY src/ /var/www/html/

EXPOSE 80
