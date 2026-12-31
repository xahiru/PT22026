<?php
require 'db.php';
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    exit('Use the Delete button.');
}
db()->prepare('DELETE FROM students WHERE id = ?')->execute([(int) ($_POST['id'] ?? 0)]);
header('Location: index.php?msg=deleted');
