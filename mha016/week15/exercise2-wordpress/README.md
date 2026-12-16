# Exercise 2 - Deploy WordPress Using Docker Compose

**Student:** Mhania Hatim (ID: 20243120016)
**Course:** Professional Training - Intermediate Level, Week 15

WordPress running in one container, MySQL in a second container, both managed by
Docker Compose. Site content and database records are stored in named Docker volumes.

![Home page](screenshots/03-home.png)

## Architecture

```
                   host port 8081
                        |
                 +------v-------+
                 |  wp_wordpress |  WordPress 6.8 + Apache
                 |  (80/tcp)     |
                 +------+--------+
                        |  wordpress:3306 via wp_network
                 +------v-------+
                 |  wp_mysql     |  MySQL 8.0
                 +------+--------+
                        |
              wp_db_data (named volume)

                 wp_wordpress_data (named volume)
                 mounted at /var/www/html in the WordPress container
```

The optional `wpcli` service is a one-off admin tool used by `setup-wordpress.sh` to
install WordPress and create the pages. It is in the `cli` Compose profile, so a plain
`docker compose up -d` starts only the WordPress and MySQL containers.

## Project structure

```
exercise2-wordpress/
├── docker-compose.yml    # db, wordpress and optional wpcli services
├── .env.example          # Ports, WordPress admin and MySQL credentials
├── setup-wordpress.sh    # Installs WordPress and creates pages with WP-CLI
├── .gitignore            # Ignores the local .env
├── screenshots/
└── README.md
```

## Requirements covered

| Requirement | Implementation |
|---|---|
| Project directory | `exercise2-wordpress/` |
| `docker-compose.yml` | Root of the project |
| Two services: WordPress and MySQL | `wordpress` and `db` services |
| Environment variables for database connectivity | `WORDPRESS_DB_*` on WordPress, `MYSQL_*` on MySQL, values in `.env` |
| Persistent volumes | `wp_db_data` and `wp_wordpress_data` named volumes |
| Port mapping | `${WORDPRESS_PORT:-8081}:80` |
| Start with Docker Compose | `docker compose up -d` |
| WordPress installation and 3+ pages | `setup-wordpress.sh` creates Home, About, Projects and Contact |
| Stop/restart and verify persistence | Documented below; database and site files live in named volumes |

## Start the application

Prerequisites: Docker Desktop with Docker Compose v2 and `bash` (Git Bash on Windows).

```bash
# 1. Go to this folder
cd exercise2-wordpress

# 2. (Optional) create a local .env with your own passwords
cp .env.example .env

# 3. Start the two containers
docker compose up -d

# 4. Install WordPress and create the pages (first run only)
bash setup-wordpress.sh
```

If you skip `.env`, Compose uses the defaults built into `docker-compose.yml` and the
setup script. The default WordPress account is:

| Setting | Default |
|---|---|
| Site URL | http://localhost:8081 |
| Admin URL | http://localhost:8081/wp-admin/ |
| Username | `mhania` |
| Password | `MhaniaWp!2026` |
| Admin email | `mhania@example.com` |

Change these in `.env` before the first run if you want different credentials.
The `.env` file is ignored by Git.

The setup script is idempotent: if WordPress is already installed it will not install
it again, and it only creates pages whose slug is missing.

> Values with spaces in `.env` are quoted in `.env.example` (for example `WP_TITLE`) so the
> script can `source` the file with Bash.

## Managing the application

### Start and stop

```bash
docker compose up -d        # start (and create on first run)
docker compose stop         # stop containers, keep them and their volumes
docker compose start        # start the existing containers again
docker compose ps           # inspect running containers
docker compose down         # remove containers and networks, keep volumes
docker compose up -d        # recreate containers from the preserved data
```

> Do **not** add `-v` to `docker compose down` if you want to keep the website and
> database records. `-v` deletes the named volumes and resets the site.

### Inspect the running containers

```bash
docker compose ps
docker ps --filter "name=wp_"
docker inspect wp_wordpress
docker inspect wp_mysql
docker compose logs -f wordpress
docker compose logs db
docker stats wp_wordpress wp_mysql
```

### Verify that WordPress can connect to MySQL

The WordPress container talks to MySQL using the service name `db` as its host. The
WordPress tables (`wp_posts`, `wp_users`, `wp_options`, ...) only exist if that
connection worked.

```bash
# View the WordPress tables created by WordPress in MySQL
docker compose exec db mysql -uwordpress -pwordpress -e "SHOW TABLES;" wordpress

# Count the published pages (Home, About, Projects, Contact)
docker compose exec db mysql -uwordpress -pwordpress -e \
  "SELECT ID, post_name, post_title, post_status FROM wp_posts WHERE post_type='page' AND post_status='publish';" wordpress
```

The same check with WP-CLI:

```bash
docker compose run --rm -T --no-deps wpcli db check
```

Expected output: `Success: The database is valid.`

### Verify persistence after stopping and restarting

```bash
# 1. Confirm the pages exist
docker compose run --rm -T --no-deps wpcli post list --post_type=page --fields=ID,post_name,post_title

# 2. Remove the containers but keep the volumes
docker compose down

# 3. Recreate them from the same volumes
docker compose up -d

# 4. Wait a few seconds, then confirm the pages are still there
docker compose run --rm -T --no-deps wpcli post list --post_type=page --fields=ID,post_name,post_title
docker compose ps
```

The pages remain because their content is stored in the `wp_db_data` MySQL volume and
the site files live in the `wp_wordpress_data` volume.

### Useful volume commands

```bash
docker volume ls | grep wp_
docker volume inspect wp_db_data
docker volume inspect wp_wordpress_data
```

## Screenshots

| File | What it shows |
|---|---|
| `screenshots/01-compose-up.png` | `docker compose up -d` starting both containers |
| `screenshots/02-compose-ps.png` | Running WordPress and MySQL containers with port 8081 |
| `screenshots/03-home.png` | Installed WordPress Home page |
| `screenshots/04-about.png` | About page |
| `screenshots/05-projects.png` | Projects page |
| `screenshots/06-contact.png` | Contact page |
| `screenshots/07-wp-admin-pages.png` | WordPress admin Pages list with the created pages |
| `screenshots/08-mysql-tables.png` | WordPress tables in the MySQL container (connection works) |
| `screenshots/09-persistence-restart.png` | Pages still present after `docker compose down` and `up` |
| `screenshots/10-persistence-site.png` | Home page served again after the down/up cycle |

## Notes

- WordPress 6.8 and MySQL 8.0 are used as separate images, not as a single all-in-one
  container, so each service can be upgraded, scaled or backed up independently.
- `wpcli` is not started by default. It shares the WordPress volume and the same database
  environment variables, which lets it manage the site from the command line.
- The site title, tagline and credentials can be changed in `.env`; rebuild/recreate with
  `docker compose down && docker compose up -d` if you change database credentials on an
  existing volume (changing MySQL credentials after initialization will require resetting
  the volume or updating the user inside MySQL).
