# Exercise 2 - Deploy WordPress Using Docker Compose

A complete WordPress website running on Docker Compose with two separate services: WordPress and MySQL.

## Architecture

```text
Exercise 2/
├── docker-compose.yml
├── db/
│   └── init/
│       └── wordpress.sql
├── pages/
│   ├── home.html
│   ├── about.html
│   ├── services.html
│   └── contact.html
├── screenshots/
│   ├── docker-compose-ps.png
│   ├── wordpress-home.png
│   ├── wordpress-about.png
│   ├── wordpress-services.png
│   └── wordpress-contact.png
└── README.md
```

### Services

| Service | Image | Purpose | Host port |
| --- | --- | --- | --- |
| `wordpress` | `wordpress:6.7-apache` | Apache + PHP + WordPress | `8082` |
| `db` | `mysql:8.0` | MySQL database | internal only |

### Configuration highlights

- **Environment variables:** database name, user, password and root password are passed to the containers as environment variables.
- **Database connection:** WordPress connects to the database using the Compose service name `db` on port `3306`.
- **Persistent volumes:** `db_data` stores the MySQL files and `wordpress_data` stores the WordPress files.
- **Network:** both services communicate over the dedicated `exercise2_wordpress_net` bridge network.
- **Port mapping:** the WordPress container's port `80` is mapped to host port `8082`.
- **Health check:** MySQL has a `mysqladmin ping` health check, and WordPress starts only after MySQL is healthy.

## Run the application

```bash
docker compose up -d
docker compose ps
```

Open <http://localhost:8082>.

The MySQL container imports `db/init/wordpress.sql` the first time the database volume is created, so the WordPress installation and all four pages are available immediately.

### WordPress admin

- URL: <http://localhost:8082/wp-admin>
- Username: `admin`
- Password: `Admin123!`

These are local demo credentials for the training exercise.

## Pages

The website contains four public pages:

| Page | URL | Purpose |
| --- | --- | --- |
| Home | `/` | Static front page with the project overview |
| About | `/about/` | Explains the Docker Compose architecture |
| Services | `/services/` | Presents the services offered by the site |
| Contact | `/contact/` | Contact information and links |

The page source content is kept in `pages/*.html` and was imported into WordPress using WP-CLI.

## Tasks performed

### Start, stop and inspect

```bash
docker compose up -d
docker compose ps
docker compose stop
docker compose start
docker compose down
```

`docker compose down` removes the containers and network but keeps the named volumes. Use
`docker compose down -v` only when a completely fresh installation is wanted.

### Verify the WordPress / MySQL connection

The WordPress site reads its pages and settings from MySQL. The screenshots show the MySQL query
returning the four published pages while both containers are running.

### Verify persistence

The containers were stopped and started again with `docker compose stop` and `docker compose start`.
The four pages remained available and the database still contained the same rows. The site was also
recreated from a clean state with `docker compose down -v` followed by `docker compose up -d`, and the
database seed restored the complete site.

## Clean start from the seed

```bash
docker compose down -v
docker compose up -d
```

## Screenshots

### Running containers and database check

![Docker Compose services and WordPress pages in MySQL](screenshots/docker-compose-ps.png)

### Home page

![WordPress home page](screenshots/wordpress-home.png)

### About page

![WordPress about page](screenshots/wordpress-about.png)

### Services page

![WordPress services page](screenshots/wordpress-services.png)

### Contact page

![WordPress contact page](screenshots/wordpress-contact.png)

## Notes

- WordPress is using the default **Twenty Twenty-Five** theme.
- The database dump contains only the `wordpress` database tables; the MySQL user and database are
  created by the official MySQL entrypoint from the environment variables.
- `wordpress:6.7-apache` and `mysql:8.0` are pinned to specific major versions for reproducibility.
