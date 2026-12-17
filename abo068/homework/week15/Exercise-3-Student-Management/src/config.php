<?php
declare(strict_types=1);

/**
 * Application configuration.
 *
 * Values come from Docker Compose environment variables. The fallbacks make
 * the image easy to run on its own during development.
 */
define('APP_NAME', 'CampusDesk');
define('DB_HOST', getenv('DB_HOST') ?: 'db');
define('DB_PORT', getenv('DB_PORT') ?: '3306');
define('DB_NAME', getenv('DB_NAME') ?: 'student_db');
define('DB_USER', getenv('DB_USER') ?: 'student_app');
define('DB_PASSWORD', getenv('DB_PASSWORD') ?: 'student_pass');
