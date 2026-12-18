# Exercise 3 - PHP + Apache image for the Student Management System
FROM php:8.3-apache

# PDO driver for MySQL
RUN docker-php-ext-install pdo_mysql

# production PHP settings (errors are logged, not shown to visitors) and no Apache ServerName warning
RUN mv "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini" \
 && echo "ServerName localhost" > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername

# application code
COPY src/ /var/www/html/

EXPOSE 80

# healthy only when PHP can also reach MySQL (health.php returns HTTP 500 otherwise)
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD ["php", "-r", "exit(@file_get_contents('http://localhost/health.php') === false ? 1 : 0);"]
