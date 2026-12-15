# Exercise 3 - Student Management System
# PHP 8.3 running on Apache, with the MySQL PDO driver enabled.
FROM php:8.3-apache

LABEL maintainer="Ossama Abouaazza" \
      project="Week 15 - Exercise 3 Student Management" \
      description="PHP/Apache student management application using MySQL"

RUN docker-php-ext-install pdo_mysql

# Keep the Apache logs visible and give the server a stable name.
RUN a2enmod headers \
    && printf 'ServerName localhost\n' >> /etc/apache2/apache2.conf

WORKDIR /var/www/html

COPY src/ /var/www/html/

EXPOSE 80

HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=5 \
  CMD php -r '$html = @file_get_contents("http://127.0.0.1/index.php"); exit($html === false ? 1 : 0);'

CMD ["apache2-foreground"]
