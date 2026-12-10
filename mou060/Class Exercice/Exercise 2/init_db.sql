CREATE USER IF NOT EXISTS wordpress_user@'%' IDENTIFIED BY 'wordpress_password';
GRANT ALL PRIVILEGES ON wordpress_db.* TO wordpress_user@'%';
FLUSH PRIVILEGES;