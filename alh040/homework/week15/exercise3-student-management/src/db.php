<?php
// Database connection. The host is the Docker Compose service name "db".
$host = getenv('DB_HOST') ?: 'db';
$name = getenv('DB_NAME') ?: 'school';
$user = getenv('DB_USER') ?: 'student_app';
$pass = getenv('DB_PASSWORD') ?: '';

$pdo = null;
$lastError = '';
// MySQL may still be starting when the app starts, so retry a few times.
for ($i = 0; $i < 10; $i++) {
    try {
        $pdo = new PDO("mysql:host=$host;dbname=$name;charset=utf8mb4", $user, $pass, [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        ]);
        break;
    } catch (PDOException $e) {
        $lastError = $e->getMessage();
        sleep(2);
    }
}
if (!$pdo) {
    http_response_code(500);
    die('Database connection failed: ' . htmlspecialchars($lastError));
}

$pdo->exec("CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_no VARCHAR(20) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    major VARCHAR(100) NOT NULL,
    year_of_study TINYINT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)");

function e($s) { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }
