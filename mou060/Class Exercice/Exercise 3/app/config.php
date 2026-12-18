<?php
// config.php - Database configuration using PDO with environment variables

// Read database configuration from environment variables
// These are set in docker-compose.yml
$host = getenv('DB_HOST') ?: 'mysql-db';
$db_name = getenv('DB_NAME') ?: 'student_management';
$db_user = getenv('DB_USER') ?: 'student_user';
$db_pass = getenv('DB_PASS') ?: 'studentpassword';

try {
    // Create PDO connection with UTF-8 encoding
    // The hostname uses the Docker Compose service name, not localhost
    $pdo = new PDO(
        "mysql:host={$host};dbname={$db_name};charset=utf8mb4",
        $db_user,
        $db_pass,
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]
    );
    // Optional: Set persistent connection options here
} catch (PDOException $e) {
    // Log the error but don't expose details in production
    error_log("Database connection failed: " . $e->getMessage());
    die("Database connection failed. Please check the configuration.");
}
?>