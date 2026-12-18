<?php
declare(strict_types=1);

// Shared helpers: database connection, HTML escaping, CSRF token, flash messages.
session_start();

// Show a friendly page (no technical details) if anything throws; the detail goes to the Apache error log.
set_exception_handler(function (Throwable $e): void {
    error_log('[student-app] ' . $e->getMessage());
    http_response_code(500);
    echo '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Error</title>'
        . '<link rel="stylesheet" href="style.css"></head><body><main class="wrap">'
        . '<h1>Something went wrong</h1><p class="msg error">The application could not reach the database. '
        . 'Check that the MySQL container is running (docker compose ps) and try again.</p></main></body></html>';
});

function env(string $key, string $default = ''): string
{
    $v = getenv($key);
    return ($v === false || $v === '') ? $default : $v;
}

/** One PDO connection per request. The host name is the Compose service name ("db"). */
function db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }
    $host = env('DB_HOST', 'db');
    $name = env('DB_NAME', 'students_db');
    $user = env('DB_USER', 'student_user');
    $pass = env('DB_PASSWORD', '');
    $dsn = "mysql:host={$host};port=3306;dbname={$name};charset=utf8mb4";

    $last = null;
    for ($try = 1; $try <= 5; $try++) {
        try {
            $pdo = new PDO($dsn, $user, $pass, [
                PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_EMULATE_PREPARES   => false,
            ]);
            break;
        } catch (PDOException $e) {
            $last = $e;
            sleep(1); // MySQL may still be starting
        }
    }
    if (!$pdo instanceof PDO) {
        throw $last ?? new RuntimeException('Cannot connect to MySQL');
    }

    // Safe to run every time: creates the table only if db/init.sql has not already done so.
    $pdo->exec(
        'CREATE TABLE IF NOT EXISTS students (
            id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(20) NOT NULL UNIQUE,
            full_name VARCHAR(100) NOT NULL,
            email VARCHAR(120) NOT NULL UNIQUE,
            course VARCHAR(100) NOT NULL,
            year_of_study TINYINT UNSIGNED NOT NULL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4'
    );
    return $pdo;
}

function h(?string $s): string
{
    return htmlspecialchars((string) $s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function csrf_token(): string
{
    if (empty($_SESSION['csrf'])) {
        $_SESSION['csrf'] = bin2hex(random_bytes(16));
    }
    return $_SESSION['csrf'];
}

function csrf_check(): void
{
    $sent = $_POST['csrf'] ?? '';
    if (!is_string($sent) || !hash_equals(csrf_token(), $sent)) {
        http_response_code(400);
        exit('Invalid form token. Go back, reload the page and try again.');
    }
}

function flash(string $type, string $text): void
{
    $_SESSION['flash'] = ['type' => $type, 'text' => $text];
}

function pull_flash(): ?array
{
    $f = $_SESSION['flash'] ?? null;
    unset($_SESSION['flash']);
    return $f;
}

function redirect(string $url): never
{
    header('Location: ' . $url);
    exit;
}

/** Validate the student form. Returns [cleanValues, errors]. */
function validate_student(array $in): array
{
    $v = [
        'student_id'    => trim((string) ($in['student_id'] ?? '')),
        'full_name'     => trim((string) ($in['full_name'] ?? '')),
        'email'         => trim((string) ($in['email'] ?? '')),
        'course'        => trim((string) ($in['course'] ?? '')),
        'year_of_study' => trim((string) ($in['year_of_study'] ?? '')),
    ];
    $e = [];
    if (!preg_match('/^[A-Za-z0-9-]{3,20}$/', $v['student_id'])) {
        $e[] = 'Student ID must be 3-20 letters, digits or dashes.';
    }
    if ($v['full_name'] === '' || mb_strlen($v['full_name']) > 100) {
        $e[] = 'Full name is required (max 100 characters).';
    }
    if (!filter_var($v['email'], FILTER_VALIDATE_EMAIL) || mb_strlen($v['email']) > 120) {
        $e[] = 'Enter a valid email address.';
    }
    if ($v['course'] === '' || mb_strlen($v['course']) > 100) {
        $e[] = 'Course is required (max 100 characters).';
    }
    if (!ctype_digit($v['year_of_study']) || (int) $v['year_of_study'] < 1 || (int) $v['year_of_study'] > 6) {
        $e[] = 'Year of study must be a number from 1 to 6.';
    }
    return [$v, $e];
}
