# Exercise 2: Deploy WordPress Using Docker Compose

## Project Objective

The objective of this exercise is to deploy a WordPress website using Docker Compose with two separate containers: one for WordPress and one for MySQL. This setup demonstrates fundamental Docker networking, volume persistence, and multi-container application deployment concepts.

## Architecture

The application consists of two services:

- **WordPress**: Runs the WordPress application framework and web server (PHP + Nginx)
- **MySQL**: Runs the MySQL database server storing all WordPress data

The two containers communicate over a Docker Compose-defined network (`wp-network`), where WordPress connects to MySQL using the service name `mysql` as the database hostname. Persistent named volumes ensure data survives container restart and removal.

## Project Structure

```
exercise-2/
├── docker-compose.yml
└── README.md
```

## Prerequisites

- Docker installed (Docker Desktop or Docker Engine)
- Docker Compose v2 (included with Docker Desktop)
- Approximately 2GB of free disk space for images and volumes

## Environment Variables

### WordPress Service

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `WORDPRESS_DB_HOST` | MySQL service hostname | `mysql` |
| `WORDPRESS_DB_USER` | Database username | `wordpress_user` |
| `WORDPRESS_DB_PASSWORD` | Database password | `wordpress_password` |
| `WORDPRESS_DB_NAME` | Database name | `wordpress_db` |

### MySQL Service

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `MYSQL_DATABASE` | Database to create automatically | `wordpress_db` |
| `MYSQL_USER` | User to create automatically | `wordpress_user` |
| `MYSQL_PASSWORD` | Password for the custom user | `wordpress_password` |
| `MYSQL_ROOT_PASSWORD` | Root user password | `root_password` |

## How to Start the Application

1. Ensure Docker is running
2. Navigate to this directory: `cd exercise-2`
3. Start the containers:
   ```
   docker compose up -d
   ```
4. Wait 30-60 seconds for MySQL to initialize and WordPress to start

## How to Access WordPress

1. Open your web browser and navigate to: `http://localhost:8080`
2. Complete the WordPress installation wizard manually
3. Follow the on-screen instructions to set up site title, admin user, and email

## Inspecting Containers and Logs

### View running containers

```
docker compose ps
```

### View container logs

- WordPress logs:
  ```
  docker compose logs -f wordpress
  ```
- MySQL logs:
  ```
  docker compose logs -f mysql
  ```
- All services:
  ```
  docker compose logs -f
  ```

### Execute commands inside containers

- WordPress container:
  ```
  docker compose exec wordpress bash
  ```
- MySQL container:
  ```
  docker compose exec mysql bash
  ```

## How to Stop and Restart Services

### Stop containers (preserves data in volumes)

```
docker compose stop
```

### Start stopped containers

```
docker compose start
```

### Restart all containers

```
docker compose restart
```

## How to Remove Containers

### Stop and remove containers (preserves volumes - data remains)

```
docker compose down
```

**Important**: Do NOT use `docker compose down -v` unless you want to delete all persistent data.

### Remove containers, networks, and volumes

```
docker compose down -v
```

This will delete the MySQL database and WordPress files stored in volumes.

## How Persistent Volumes Work

Two named volumes are defined in `docker-compose.yml`:

1. **`wp_files`**: Persists WordPress application files (themes, plugins, uploads) at `/var/www/html` inside the WordPress container
2. **`mysql_data`**: Persists MySQL database data at `/var/lib/mysql` inside the MySQL container

When containers are stopped, removed, or recreated, the data in these named volumes remains intact on the host machine. To verify:

```
docker volume ls
```

You should see `wp_files` and `mysql_data` volumes. Even after `docker compose down`, the data persists. To reclaim disk space, manually remove the volumes:

```
docker volume rm wp_files mysql_data
```

## Manual WordPress Installation

1. Start the application with `docker compose up -d`
2. Open `http://localhost:8080` in your web browser
3. Select your language
4. Enter site information (site title, admin username, password, email)
5. Click "Install WordPress"
6. After installation, log in at `http://localhost:8080/wp-admin`

### Create Required Pages

After logging into the WordPress admin dashboard:

1. Go to **Pages > Add New**
2. Create **Home** page - add content and publish
3. Create **About** page - add content and publish
4. Create **Contact** page - add content and publish

These three pages (Home, About, Contact) are the minimum requirement for this exercise.

## Verification Commands

### Start and verify

```bash
docker compose up -d
docker compose ps
# Should show both wordpress and mysql containers running as Up status
```

### Test persistence

```bash
docker compose down
docker compose up -d
docker compose ps
# Containers restart and data should still be available
```

### Verify data survives container removal

```bash
docker compose down
# Do NOT use docker compose down -v
docker compose up -d
# WordPress installation and database data should persist
```