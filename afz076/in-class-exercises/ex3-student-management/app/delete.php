<?php
require 'config.php';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $stmt = $pdo->prepare('DELETE FROM students WHERE id = ?');
    $stmt->execute([(int)($_POST['id'] ?? 0)]);
    header('Location: index.php?msg=' . urlencode('Student deleted.'));
    exit;
}
header('Location: index.php');
