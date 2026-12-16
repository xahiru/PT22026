<?php
declare(strict_types=1);

/**
 * Database connection and shared helpers for the Student Management System.
 *
 * Connection settings are read from the container environment (see
 * docker-compose.yml). The defaults match the Compose service name and
 * credentials, so the application also runs with no local .env file.
 */

/**
 * Read an environment variable, falling back to a default when it is unset or empty.
 */
function env_value(string $name, string $default): string
{
    $value = getenv($name);

    if ($value === false || $value === '') {
        $value = $_ENV[$name] ?? $_SERVER[$name] ?? null;
    }

    return ($value === null || $value === '') ? $default : (string) $value;
}

/**
 * Return a shared MySQL connection, retrying while the database container starts.
 *
 * @throws RuntimeException when MySQL cannot be reached after all attempts.
 */
function db(): mysqli
{
    static $connection = null;

    if ($connection instanceof mysqli) {
        return $connection;
    }

    mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);

    $host = env_value('DB_HOST', 'db');
    $port = (int) env_value('DB_PORT', '3306');
    $name = env_value('DB_NAME', 'student_management');
    $user = env_value('DB_USER', 'student_app');
    $password = env_value('DB_PASSWORD', 'student_pass');
    $attempts = max(1, (int) env_value('DB_CONNECT_ATTEMPTS', '30'));
    $delaySeconds = max(0, (int) env_value('DB_CONNECT_DELAY', '2'));

    $lastError = null;

    for ($attempt = 1; $attempt <= $attempts; $attempt++) {
        try {
            $candidate = new mysqli($host, $user, $password, $name, $port);
            $candidate->set_charset('utf8mb4');
            $connection = $candidate;

            return $connection;
        } catch (mysqli_sql_exception $exception) {
            $lastError = $exception;

            if ($attempt < $attempts) {
                sleep($delaySeconds);
            }
        }
    }

    error_log(sprintf(
        'Student Management System: database connection failed after %d attempts: %s',
        $attempts,
        $lastError?->getMessage() ?? 'unknown error'
    ));

    throw new RuntimeException('Unable to connect to the MySQL database.', 0, $lastError);
}

/**
 * Start the PHP session if it has not been started yet.
 */
function start_session(): void
{
    if (session_status() !== PHP_SESSION_ACTIVE) {
        session_start();
    }
}

/**
 * Escape a value for safe output in HTML.
 */
function e(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

/**
 * Queue a one-time flash message for the next rendered page.
 *
 * @param string $type One of "success", "error", or "info".
 */
function flash(string $type, string $message): void
{
    start_session();

    if (!isset($_SESSION['flash']) || !is_array($_SESSION['flash'])) {
        $_SESSION['flash'] = [];
    }

    $_SESSION['flash'][] = [
        'type' => $type,
        'message' => $message,
    ];
}

/**
 * Remove and return all queued flash messages.
 *
 * @return array<int, array{type: string, message: string}>
 */
function pull_flashes(): array
{
    start_session();

    $flashes = $_SESSION['flash'] ?? [];
    unset($_SESSION['flash']);

    return is_array($flashes) ? $flashes : [];
}

/**
 * Redirect with HTTP 303 so that a refresh does not resubmit a form.
 */
function redirect(string $location): never
{
    header('Location: ' . $location, true, 303);
    exit;
}

/**
 * Convert a request value to a positive integer, or return null when it is invalid.
 */
function positive_int(mixed $value): ?int
{
    $filtered = filter_var($value, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);

    return $filtered === false ? null : $filtered;
}

/**
 * Read one scalar POST field as a trimmed string.
 */
function post_string(string $key): string
{
    $value = $_POST[$key] ?? '';

    return is_string($value) ? trim($value) : '';
}

/**
 * Collect and normalise the student fields submitted by the add/edit forms.
 *
 * @return array{full_name: string, email: string, phone: string, major: string, year_of_study: string}
 */
function student_fields_from_post(): array
{
    return [
        'full_name' => post_string('full_name'),
        'email' => post_string('email'),
        'phone' => post_string('phone'),
        'major' => post_string('major'),
        'year_of_study' => post_string('year_of_study'),
    ];
}

/**
 * Validate student form input and return field-keyed error messages.
 *
 * @param array<string, string> $data
 * @return array<string, string>
 */
function validate_student(array $data): array
{
    $errors = [];

    $fullName = $data['full_name'] ?? '';
    if ($fullName === '') {
        $errors['full_name'] = 'Full name is required.';
    } elseif (strlen($fullName) > 120) {
        $errors['full_name'] = 'Full name must not exceed 120 characters.';
    }

    $email = $data['email'] ?? '';
    if ($email === '') {
        $errors['email'] = 'Email address is required.';
    } elseif (strlen($email) > 190) {
        $errors['email'] = 'Email address must not exceed 190 characters.';
    } elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $errors['email'] = 'Enter a valid email address.';
    }

    $phone = $data['phone'] ?? '';
    if ($phone === '') {
        $errors['phone'] = 'Phone number is required.';
    } elseif (strlen($phone) > 30) {
        $errors['phone'] = 'Phone number must not exceed 30 characters.';
    } elseif (!preg_match('/^[0-9+().\- ]{6,30}$/', $phone)) {
        $errors['phone'] = 'Enter a valid phone number using digits, spaces, +, -, dots, or parentheses.';
    }

    $major = $data['major'] ?? '';
    if ($major === '') {
        $errors['major'] = 'Major is required.';
    } elseif (strlen($major) > 120) {
        $errors['major'] = 'Major must not exceed 120 characters.';
    }

    $year = $data['year_of_study'] ?? '';
    if ($year === '') {
        $errors['year_of_study'] = 'Year of study is required.';
    } elseif (filter_var($year, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1, 'max_range' => 6]]) === false) {
        $errors['year_of_study'] = 'Select a year of study between 1 and 6.';
    }

    return $errors;
}

/**
 * Find one student by ID, or return null when the record does not exist.
 *
 * @return array<string, string|int|null>|null
 */
function find_student(int $id): ?array
{
    $statement = db()->prepare(
        'SELECT id, full_name, email, phone, major, year_of_study, created_at FROM students WHERE id = ? LIMIT 1'
    );
    $statement->bind_param('i', $id);
    $statement->execute();

    $result = $statement->get_result();
    $student = $result ? $result->fetch_assoc() : null;
    $statement->close();

    return $student ?: null;
}

/**
 * Render queued flash messages and clear them from the session.
 */
function render_flashes(): void
{
    $flashes = pull_flashes();

    if ($flashes === []) {
        return;
    }

    echo '<div class="flash-stack" aria-live="polite">';

    foreach ($flashes as $flash) {
        $type = $flash['type'] ?? 'info';
        if (!is_string($type) || !in_array($type, ['success', 'error', 'info'], true)) {
            $type = 'info';
        }

        $message = $flash['message'] ?? '';
        if (!is_string($message) || $message === '') {
            continue;
        }

        printf(
            '<div class="alert alert-%s" role="%s">%s</div>',
            e($type),
            $type === 'error' ? 'alert' : 'status',
            e($message)
        );
    }

    echo '</div>';
}

/**
 * Output the shared page header, navigation bar, and opening main element.
 *
 * @param string $title  Page title shown in the browser tab.
 * @param string $active Active navigation item: "students", "add", or "".
 */
function render_header(string $title, string $active = ''): void
{
    $studentsActive = $active === 'students';
    $addActive = $active === 'add';
    ?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title><?= e($title) ?> | Student Management System</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<header class="site-header">
    <div class="container nav-container">
        <a class="brand" href="index.php" aria-label="Student Management System home">
            <span class="brand-mark" aria-hidden="true">SM</span>
            <span class="brand-text">
                <span class="brand-title">Student Management</span>
                <span class="brand-subtitle">Academic Records Portal</span>
            </span>
        </a>
        <nav class="nav" aria-label="Main navigation">
            <a class="nav-link<?= $studentsActive ? ' is-active' : '' ?>" href="index.php"<?= $studentsActive ? ' aria-current="page"' : '' ?>>Students</a>
            <a class="nav-link<?= $addActive ? ' is-active' : '' ?>" href="add.php"<?= $addActive ? ' aria-current="page"' : '' ?>>Add Student</a>
        </nav>
    </div>
</header>
<main class="container page">
<?php render_flashes(); ?>
<?php
}

/**
 * Close the main element and output the shared page footer.
 */
function render_footer(): void
{
    ?>
</main>
<footer class="site-footer">
    <div class="container footer-inner">
        <p>Student Management System</p>
        <p>PHP 8.2 &middot; MySQL 8.0 &middot; Docker Compose</p>
    </div>
</footer>
</body>
</html>
    <?php
}

/**
 * Render a friendly 503 page when the database cannot be reached.
 *
 * The technical error is written to the Apache/PHP log and is not shown to
 * the user. The retry loop in db() normally hides MySQL startup delays.
 */
function render_db_error(Throwable $error): never
{
    error_log('Student Management System: database error: ' . $error->getMessage());

    if (!headers_sent()) {
        http_response_code(503);
        header('Retry-After: 5');
    }

    render_header('Database Unavailable');
    ?>
<section class="card notice-card">
    <p class="eyebrow">Connection Issue</p>
    <h1 class="notice-title">The database is not ready yet</h1>
    <p class="notice-text">
        The application could not reach the MySQL database. On a first start, MySQL may still be
        initializing its data directory and importing the sample student records.
    </p>
    <p class="notice-text">
        Wait a few seconds, then refresh this page. If the problem continues, check that the
        <code>db</code> service is healthy with <code>docker compose ps</code> and review its logs
        with <code>docker compose logs db</code>.
    </p>
    <a class="btn btn-primary" href="index.php">Refresh page</a>
</section>
    <?php
    render_footer();
    exit;
}
