<?php
require 'config.php';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $stmt = $conn->prepare("DELETE FROM students WHERE id = ?");
    $stmt->execute([(int)$_POST['id']]);
}
header('Location: index.php');
exit;