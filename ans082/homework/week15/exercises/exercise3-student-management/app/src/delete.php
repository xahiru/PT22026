<?php
declare(strict_types=1);
require __DIR__ . '/config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    redirect('index.php');
}
csrf_check();

$id = filter_var($_POST['id'] ?? '', FILTER_VALIDATE_INT);
if ($id) {
    $stmt = db()->prepare('DELETE FROM students WHERE id = :id');
    $stmt->execute([':id' => $id]);
    flash('ok', $stmt->rowCount() ? 'Student deleted.' : 'Student not found.');
} else {
    flash('error', 'Invalid student.');
}
redirect('index.php');
