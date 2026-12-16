<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';
require_once __DIR__ . '/functions.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    redirect('index.php');
}

$pdo = getPDO();
$id = (int) ($_POST['id'] ?? 0);

if ($id <= 0) {
    redirect('index.php?msg=notfound');
}

$stmt = $pdo->prepare('DELETE FROM students WHERE id = :id');
$stmt->execute([':id' => $id]);

redirect($stmt->rowCount() > 0 ? 'index.php?msg=deleted' : 'index.php?msg=notfound');
