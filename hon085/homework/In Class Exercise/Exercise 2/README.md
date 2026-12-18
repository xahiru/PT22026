# Exercise 2 • Off Campus

A local WordPress journal with three editable pages about weekends in Kunming. WordPress connects to MySQL at `db:3306`. The two named volumes keep the WordPress installation and database. The theme files are read-only mounts, so their source remains in this folder.

## Install and inspect

Run from this folder in PowerShell with Docker Desktop running.

```powershell
docker compose up -d --wait
docker compose exec -T -u www-data wordpress php /opt/setup.php install
docker compose ps
docker compose exec -T -u www-data wordpress php /opt/setup.php check
```

Open [Off Campus](http://127.0.0.1:8082/) and follow **Lake walk** and **Match day**. Use this exact host name. The installer sets up the database, selects the custom theme and creates the Home, Lake walk and Match day pages. Repeating install preserves edits to those pages. The check command reads their IDs and content checksums from MySQL.

## Verify saved content

```powershell
docker compose stop
docker compose start --wait
docker compose exec -T -u www-data wordpress php /opt/setup.php check
```

Compare the output with the first check. To test replacement as well, run `docker compose down`, then `docker compose up -d --wait` and the check again. Do not add `-v` to down if you want to retain the data.

## Edit the site

The installer generates a random administrator password. To set a new one and see it in your own terminal, run the command below. This changes the password each time.

```powershell
docker compose exec -T -u www-data wordpress php /opt/setup.php reset-password
```

Sign in at [WordPress admin](http://127.0.0.1:8082/wp-admin/) as `journaladmin`. Open **Pages**, select a page and save your changes. Keep the password private and out of screenshots. No working admin password is stored in this repository.

## Local configuration

Only port 8082 is published to the host. The Compose database password is for local practice only. To override it, set `JOURNAL_DB_PASSWORD` in a private `.env` file before creating the database volume. The WordPress theme requires the three page slugs `home`, `lake-walk` and `match-day`.
