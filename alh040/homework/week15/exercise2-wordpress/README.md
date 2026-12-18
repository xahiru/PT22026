# Exercise 2 - Deploy WordPress Using Docker Compose

Student: NEHAL_20243120040

WordPress and MySQL run in **two separate containers**, managed by one
`docker-compose.yml`.

## Configuration

| Item | Value |
|------|-------|
| Services | `wordpress` (wordpress:latest), `db` (mysql:8.0) |
| Database connection | `WORDPRESS_DB_HOST=db:3306` (the Compose service name) |
| Credentials | Environment variables in `docker-compose.yml` (`MYSQL_*` for MySQL, `WORDPRESS_DB_*` for WordPress), demo values for local use only |
| Persistent volumes | `db_data` -> `/var/lib/mysql`, `wp_data` -> `/var/www/html` |
| Port mapping | host `8000` -> container `80` |

## Commands

```bash
# Start the application
docker compose up -d

# Inspect the running containers
docker compose ps
docker inspect wp-app

# Verify that WordPress can connect to MySQL
docker compose exec db mysql -uwpuser -pwp_pass_2026 wordpress -e "SHOW TABLES;"

# Open http://localhost:8000 and complete the WordPress installation,
# then create at least three pages (Home, About, Contact).

# Stop and restart, then check the data is still there
docker compose down        # removes containers, keeps the volumes
docker compose up -d
docker compose exec db mysql -uwpuser -pwp_pass_2026 wordpress \
  -e "SELECT ID, post_title, post_status FROM wp_posts WHERE post_type='page';"
```

## Website

The site "Nehal's WordPress Site" has three published pages: **Home**, **About** and
**Contact**. They are still there after `docker compose down` and `docker compose up -d`,
because the content lives in the named volumes.

## Screenshots

See the `screenshots/` folder.
