<?php
// Connects to MySQL using the Docker Compose service name (DB_HOST=db).
$host = getenv('DB_HOST') ?: 'db';
$name = getenv('DB_NAME') ?: 'students_db';
$user = getenv('DB_USER') ?: 'student_user';
$pass = getenv('DB_PASSWORD') ?: '';

$pdo = null;
for ($try = 1; $try <= 15; $try++) {
    try {
        $pdo = new PDO("mysql:host=$host;dbname=$name;charset=utf8mb4", $user, $pass, [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        ]);
        break;
    } catch (PDOException $e) {
        if ($try === 15) {
            http_response_code(500);
            die('Cannot connect to the database at "' . htmlspecialchars($host) . '".');
        }
        sleep(2);
    }
}

$pdo->exec('CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_number VARCHAR(20) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    major VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)');

function e(string $text): string {
    return htmlspecialchars($text, ENT_QUOTES, 'UTF-8');
}

function validate(array $in): array {
    $data = [
        'student_number' => trim($in['student_number'] ?? ''),
        'full_name'      => trim($in['full_name'] ?? ''),
        'email'          => trim($in['email'] ?? ''),
        'major'          => trim($in['major'] ?? ''),
    ];
    $errors = [];
    if ($data['student_number'] === '' || strlen($data['student_number']) > 20) {
        $errors[] = 'Student number is required (up to 20 characters).';
    }
    if ($data['full_name'] === '' || strlen($data['full_name']) > 100) {
        $errors[] = 'Full name is required (up to 100 characters).';
    }
    if (!filter_var($data['email'], FILTER_VALIDATE_EMAIL)) {
        $errors[] = 'Please enter a valid email address.';
    }
    if ($data['major'] === '' || strlen($data['major']) > 100) {
        $errors[] = 'Major is required (up to 100 characters).';
    }
    return [$data, $errors];
}
