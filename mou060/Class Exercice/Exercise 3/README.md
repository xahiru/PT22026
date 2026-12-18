# Student Management System

A complete Student Management System built with PHP, MySQL, and Docker Compose. This application demonstrates CRUD (Create, Read, Update, Delete) operations with proper database integration, containerization, and modern UI design.

## Architecture

The application follows a classic three-tier architecture:

- **Presentation Layer**: HTML5, CSS3, and Bootstrap 5 for responsive UI
- **Business Layer**: PHP 8.2 with PDO for database operations
- **Data Layer**: MySQL 8.2 for persistent data storage

All components are containerized using Docker and orchestrated with Docker Compose.

## Technologies

- **PHP 8.2** - Server-side scripting language
- **MySQL 8.2** - Relational database management system
- **Apache** - Web server
- **Bootstrap 5** - CSS framework for responsive design
- **Docker** - Containerization platform
- **Docker Compose** - Container orchestration

## Project Structure

```
exercise-3/
├── Dockerfile              # PHP Apache image with MySQL extension
├── docker-compose.yml      # Two-service orchestration (php-app + mysql-db)
├── app/
│   ├── config.php          # Database configuration with PDO
│   └── index.php           # Main dashboard with CRUD operations
├── database/
│   └── init.sql           # Database schema initialization
└── README.md              # Project documentation
```

## Prerequisites

- [Docker](https://docs.docker.com/engine/install/) (version 20.10 or higher)
- [Docker Compose](https://docs.docker.com/compose/install/) (version 2.20 or higher)
- Git (optional, for cloning)

## Environment Configuration

The application uses environment variables for database configuration, which are defined in the `docker-compose.yml` file. No additional `.env` file is required for Docker-based deployment.

### Docker-Compose Environment Variables

The following environment variables are configured in `docker-compose.yml`:

| Variable | Value | Description |
|----------|-------|-------------|
| `MYSQL_DATABASE` | `student_management` | Database name |
| `MYSQL_ROOT_PASSWORD` | `rootpassword` | Root user password |
| `MYSQL_USER` | `student_user` | Application database user |
| `MYSQL_PASSWORD` | `studentpassword` | Application user password |

The PHP application reads these variables using `getenv()` in `config.php`.

## Docker Build and Startup

### 1. Build and Start Containers

```bash
docker compose up -d --build
```

This command:
- Builds the PHP Apache image using the Dockerfile
- Starts the MySQL database container
- Creates a Docker network for inter-container communication
- Starts the PHP application container

### 2. Verify Containers are Running

```bash
docker compose ps
```

Expected output:
```
NAME                            COMMAND               SERVICE         STATUS          PORTS
student_management_mysql_1      "docker-entrypoint.sh"   mysql-db      healthy         0.0.0.0:3306->3306/tcp
student_management_php_1        "apache2-foreground"   php-app       running         0.0.0.0:8080->80/tcp
```

### 3. View Application Logs

```bash
docker compose logs -f php-app
```

To see MySQL logs:
```bash
docker compose logs -f mysql-db
```

## Accessing the Application

- **Web Interface**: Open your browser and navigate to `http://localhost:8080`
- **MySQL Client**: Connect to MySQL on `localhost:3306` using the configured credentials

## Database Information

### Database: `student_management`

The application creates and uses a MySQL database named `student_management`.

### Students Table Schema

```sql
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    age INT NOT NULL CHECK (age >= 18 AND age <= 100),
    major VARCHAR(50) DEFAULT 'General Studies',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### Sample Data

The table includes a CHECK constraint to ensure age is between 18 and 100, and a UNIQUE constraint on email to prevent duplicate entries.

## Testing CRUD Operations

### Create Student

1. Navigate to `http://localhost:8080?page=add`
2. Fill in the form with:
   - Full name (required)
   - Email (required, valid format)
   - Age (between 18-100)
   - Major (select from dropdown)
3. Click "Add Student"
4. Verify success message and student appears in the dashboard

### View Students

- The dashboard displays all registered students in a clean table
- Table shows: ID, Full Name, Email, Age, Major, Registration Date, and Actions
- Students are listed in descending order by registration date

### Update Student

1. Click "Edit" on any student row
2. Modify the fields as needed
3. Click "Update Student"
4. Verify success message and changes reflect in the dashboard

### Delete Student

1. Click "Delete" on any student row
2. Confirm the deletion in the confirmation dialog
3. The record is permanently removed
4. Verify the student no longer appears in the table

## Docker Verification Results

### Check Database Persistence

After running the application, verify that student data persists even after container restarts:

```bash
# Stop containers
docker compose down

# Start containers again
docker compose up -d

# Check that data is still accessible
docker compose exec mysql-db mysql -u root -prootpassword student_management -e "SELECT * FROM students;"
```

### Expected Docker Verification Commands

```bash
# Build and start
docker compose up -d --build

# Check running containers
docker compose ps

# View logs
docker compose logs

# Stop
docker compose stop

# Restart
docker compose restart

# Full cleanup
docker compose down -v
```

## Stop, Restart and Cleanup

### Stop Containers

```bash
docker compose stop
```

### Restart Containers

```bash
docker compose restart
```

### Full Cleanup (Removes Volumes and Data)

```bash
docker compose down -v
```

This removes the MySQL named volume and all persistent data. Use with caution.

### Remove Untreated Resources

```bash
docker system prune -a
```

## Security Features

- **PDO Prepared Statements**: All SQL queries use prepared statements to prevent SQL injection
- **Input Validation**: Server-side validation for all form fields
- **Output Escaping**: `htmlspecialchars()` used for all HTML output to prevent XSS
- **POST-Redirect-GET**: Form submissions use POST requests with redirects
- **Database Credentials**: Not exposed in frontend code; read from environment variables via `getenv()`
- **Input Sanitization**: Trimmed and validated before database operations

## Development

### Adding New Features

1. Modify `app/index.php` to add new functionality
2. Update the database schema in `database/init.sql` if needed
3. Rebuild the Docker image: `docker compose up -d --build`

### Customizing the Appearance

- The CSS variables in `app/index.php` control the color scheme
- Bootstrap 5 is already integrated for rapid UI development
- Additional custom styles can be added to the `<style>` section in `index.php`