<?php
// Database connection. The host is the Compose service name "db".
$host = getenv("DB_HOST") ?: "db";
$user = getenv("DB_USER") ?: "smsuser";
$pass = getenv("DB_PASSWORD") ?: "";
$name = getenv("DB_NAME") ?: "student_db";

try {
    $pdo = new PDO("mysql:host=$host;dbname=$name;charset=utf8mb4", $user, $pass);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
} catch (PDOException $e) {
    die("Database connection failed: " . $e->getMessage());
}