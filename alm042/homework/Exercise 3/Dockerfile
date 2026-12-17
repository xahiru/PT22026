FROM php:8.2-apache

LABEL org.opencontainers.image.title="exercise3-student-management" \
      org.opencontainers.image.description="PHP and MySQL student management application" \
      org.opencontainers.image.source="https://github.com/Abudy512/PT22026"

RUN docker-php-ext-install pdo pdo_mysql

COPY src/ /var/www/html/

EXPOSE 80
