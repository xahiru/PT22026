<?php
declare(strict_types=1);
// Proves that the PHP container can talk to the MySQL container.
// Returns HTTP 500 (via the exception handler) if the database is unreachable.
require __DIR__ . '/config.php';

$pdo = db();
$version = (string) $pdo->query('SELECT VERSION()')->fetchColumn();
$database = (string) $pdo->query('SELECT DATABASE()')->fetchColumn();
$now = (string) $pdo->query('SELECT NOW()')->fetchColumn();
$count = (int) $pdo->query('SELECT COUNT(*) FROM students')->fetchColumn();

if (isset($_GET['json'])) {
    header('Content-Type: application/json');
    echo json_encode([
        'status' => 'ok', 'db_host' => env('DB_HOST', 'db'), 'database' => $database,
        'mysql_version' => $version, 'students' => $count, 'server_time' => $now,
    ]);
    exit;
}

$pageTitle = 'Database status';
require __DIR__ . '/header.php';
?>
<h1>PHP &harr; MySQL connection</h1>
<p class="msg ok">Connected successfully.</p>
<table class="kv">
  <tr><th>Database host (Compose service name)</th><td><?= h(env('DB_HOST', 'db')) ?></td></tr>
  <tr><th>Database name</th><td><?= h($database) ?></td></tr>
  <tr><th>MySQL version</th><td><?= h($version) ?></td></tr>
  <tr><th>Student records</th><td><?= $count ?></td></tr>
  <tr><th>MySQL server time</th><td><?= h($now) ?></td></tr>
</table>
<p><a href="health.php?json=1">View as JSON</a></p>
<?php require __DIR__ . '/footer.php'; ?>
