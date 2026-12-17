<?php
// Database connection. Values come from environment variables set in docker-compose.yml.
// DB_HOST is the Compose service name ("db"), which Docker's network resolves to the MySQL container.
$host = getenv('DB_HOST') ?: 'db';
$name = getenv('DB_NAME') ?: 'students_db';
$user = getenv('DB_USER') ?: 'student_user';
$pass = getenv('DB_PASS') ?: 'student_pass';

try {
    $pdo = new PDO("mysql:host=$host;dbname=$name;charset=utf8mb4", $user, $pass, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    ]);
} catch (PDOException $e) {
    http_response_code(500);
    die('Database connection failed: ' . htmlspecialchars($e->getMessage()));
}

function h($value) {
    return htmlspecialchars((string)$value, ENT_QUOTES, 'UTF-8');
}
