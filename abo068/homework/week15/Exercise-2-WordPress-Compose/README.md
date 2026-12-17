# Exercise 2 — WordPress with MySQL using Docker Compose

A complete WordPress website running in its own container with a separate MySQL container, persistent volumes, an explicit bridge network, and a one-off WP-CLI service for administration.

## Services

| Service | Image | Purpose | Host port |
| --- | --- | --- | --- |
| `db` | `mysql:8.0` | WordPress database | internal 3306 |
| `wordpress` | `wordpress:latest` | Apache + PHP + WordPress | **8082 → 80** |
| `wpcli` | `wordpress:cli` | One-off WP-CLI commands (`tools` profile) | none |

- Network: `wp-week15-network`
- Database volume: `wp-week15-db-data`
- WordPress volume: `wp-week15-content`

## Project layout

```text
Exercise-2-WordPress-Compose/
├── docker-compose.yml
├── .env.example
├── setup-wordpress.sh
├── content/
│   ├── home.html
│   ├── about.html
│   ├── projects.html
│   └── contact.html
└── README.md
```

## Start the stack

```bash
cp .env.example .env      # optional; Compose already has local defaults
docker compose up -d
docker compose ps
```

Wait until both `wp-week15-db` and `wp-week15-site` are healthy. Then finish the WordPress installation and build the demo site:

```bash
bash setup-wordpress.sh
```

On Windows, run the script from **Git Bash**. It is idempotent: re-running it reuses existing pages and the existing menu.

The script:

1. Verifies that WordPress is reachable.
2. Installs WordPress core if it is not installed yet.
3. Downloads and activates the Astra theme (version 4.14.4).
4. Creates four published pages: **Home**, **About**, **Projects**, and **Contact**, using the content in `content/`.
5. Makes **Home** the static front page and hides duplicate page titles.
6. Creates and assigns the **Primary Menu** to the header.
7. Removes the default “Sample Page”.

### Local demo login

| Item | Value |
| --- | --- |
| Website | <http://localhost:8082> |
| Admin | <http://localhost:8082/wp-admin/> |
| Username | `ossama` |
| Password | `Week15!WordPress` |
| Email | `oussamaabouaazza@gmail.com` |

These credentials are local demo values and can be overridden with `WP_ADMIN_USER`, `WP_ADMIN_PASSWORD`, and `WP_ADMIN_EMAIL` when running the setup script.

## Exercise tasks

```bash
# Start / stop
docker compose up -d
docker compose stop
docker compose start

# Inspect the running containers
docker compose ps

# View logs
docker compose logs --tail=50 wordpress
docker compose logs --tail=20 db

# Verify the WordPress ↔ MySQL connection
docker compose run --rm --no-deps -T --entrypoint wp wpcli db check
docker compose run --rm --no-deps -T --entrypoint wp wpcli post list \
  --post_type=page --post_status=publish --fields=ID,post_title,post_name

# Browse the WordPress tables directly
docker compose exec -T db mysql -uroot -prootpass2026 wordpress -e "SHOW TABLES;"

# Stop the containers, then start them again. The named volumes preserve the site.
docker compose down
docker compose up -d
docker compose run --rm --no-deps -T --entrypoint wp wpcli post list \
  --post_type=page --post_status=publish --fields=ID,post_title
```

> `docker compose down` removes the containers and the network but keeps the named volumes. Use `docker compose down -v` only when you intentionally want to erase the site and database.

## Pages created

| Page | URL | Content |
| --- | --- | --- |
| Home | `/` | Introduction, three focus areas, working principle |
| About | `/about/` | Education, working style, toolbox |
| Projects | `/projects/` | Four coursework and homework projects |
| Contact | `/contact/` | Email, GitHub, location, availability |

## Persistence verification

After adding or changing content:

```bash
docker compose stop
docker compose start
# Reload http://localhost:8082 — the pages and edits are still there.
```

The database lives in the `wp-week15-db-data` volume, and the WordPress files and uploads live in `wp-week15-content`. Both survive container removal and recreation.

## Notes

- `.env` is listed in `.gitignore`; commit `.env.example` instead. The Compose file contains matching local defaults so the stack starts even without `.env`.
- The theme download is performed with `curl` inside the WP-CLI container and then installed from a local zip. This avoids a WordPress HTTP API download issue seen in this environment.
- The `wpcli` service uses UID/GID `33:33` to match ownership of the WordPress volume.
- The site uses only local assets and the bundled WordPress core; no external page builder is required.

## Screenshots

- [`../screenshots/exercise2/home.png`](../screenshots/exercise2/home.png)
- [`../screenshots/exercise2/about.png`](../screenshots/exercise2/about.png)
- [`../screenshots/exercise2/projects.png`](../screenshots/exercise2/projects.png)
- [`../screenshots/exercise2/contact.png`](../screenshots/exercise2/contact.png)
- [`../screenshots/exercise2/wp-admin-pages.png`](../screenshots/exercise2/wp-admin-pages.png)
- [`../screenshots/terminal/exercise2.png`](../screenshots/terminal/exercise2.png)
