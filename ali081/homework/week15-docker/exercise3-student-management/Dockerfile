FROM php:8.3-apache

LABEL maintainer="Alizada Mohammad"
LABEL description="StudentHub Student Management System"

RUN docker-php-ext-install pdo pdo_mysql

COPY app/ /var/www/html/

EXPOSE 80