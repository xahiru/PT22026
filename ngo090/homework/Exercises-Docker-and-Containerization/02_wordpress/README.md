# WordPress Website with Docker Compose

This project is Exercise 2: deploying a WordPress website with Docker Compose.

<p align="center">
  <img src="screenshoots/img2.png" alt="Screenshot" width="600">
</p>

The application uses two containers:

- **WordPress**: runs the website and is available through the browser.
- **MySQL**: stores the WordPress database.

## Project structure

```text
02_wordpress/
├── docker-compose.yml
├── README.md
└── screenshoots/
    └── screenshots of the running application
```

## Requirements

- Docker Desktop
- Docker Compose
- A web browser

## Start the application

Open PowerShell in this folder and run:

```powershell
docker compose up -d
```

Check the running services:

```powershell
docker compose ps
```

Both the WordPress and MySQL services should be running.

## Open WordPress

Open the following address in a browser:

<http://localhost:8081>

Complete the WordPress installation, then create these pages:

- Home
- About
- Contact

The WordPress container connects to MySQL using the Compose service name `db`.

## Stop and restart

Stop the containers without deleting the data:

```powershell
docker compose stop
```

Start them again:

```powershell
docker compose start
```

After restarting, open <http://localhost:8081> and confirm that the WordPress pages are still available.

## View logs

```powershell
docker compose logs
```

To view logs for only one service:

```powershell
docker compose logs wordpress
docker compose logs db
```

## Storage

Two Docker volumes preserve the application data:

- `wordpress_files` stores WordPress files.
- `mysql_data` stores the MySQL database.

Avoid using `docker compose down -v` unless you intentionally want to delete these volumes and the stored WordPress data.

## Screenshots

Screenshots showing the running containers and WordPress website are stored in the `screenshoots` folder.
