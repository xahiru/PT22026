<?php
session_start();
$_SESSION['token'] ??= bin2hex(random_bytes(24));
$db = new PDO('mysql:host='.getenv('DB_HOST').';dbname='.getenv('DB_NAME').';charset=utf8mb4',
    getenv('DB_USER'), getenv('DB_PASSWORD'), [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
$db->exec('CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL, course VARCHAR(100) NOT NULL)');
function esc($s) { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); }
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!hash_equals($_SESSION['token'], $_POST['token'] ?? '')) {
        http_response_code(403);
        exit;
    }
    $id = (int)($_POST['id'] ?? 0);
    if (isset($_POST['delete'])) {
        $db->prepare('DELETE FROM students WHERE id=?')->execute([$id]);
    } else {
        $name = trim($_POST['name']);
        $course = trim($_POST['course']);
        if (!$name || !$course || strlen($name)>100 || strlen($course)>100) {
            http_response_code(400);
            exit('Enter a name and course of up to 100 bytes each.');
        }
        if ($id) {
            $db->prepare('UPDATE students SET name=?,course=? WHERE id=?')->execute([$name,$course,$id]);
        } else {
            $db->prepare('INSERT INTO students(name,course) VALUES(?,?)')->execute([$name,$course]);
        }
    }
    header('Location: /', true, 303);
    exit;
}
$find = $db->prepare('SELECT * FROM students WHERE id=?');
$find->execute([(int)($_GET['edit'] ?? 0)]);
$edit = $find->fetch();
$rows = $db->query('SELECT * FROM students ORDER BY id')->fetchAll();
?>
<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="style.css"><title>Student directory</title>
<main><b>CAMPUS / REGISTRATION</b><header><h1>Student directory</h1><strong><?= count($rows) ?> enrolled</strong></header>
<section><form method="post">
<input type="hidden" name="token" value="<?= $_SESSION['token'] ?>">
<input type="hidden" name="id" value="<?= $edit['id'] ?? 0 ?>">
<input name="name" aria-label="Student name" required maxlength="100" placeholder="Student name" value="<?= esc($edit['name'] ?? '') ?>">
<input name="course" aria-label="Course" required maxlength="100" placeholder="Course" value="<?= esc($edit['course'] ?? '') ?>">
<button><?= $edit ? 'Save changes' : 'Add student' ?></button>
<?php if ($edit): ?><a href="/">Cancel</a><?php endif ?>
</form></section><ul>
<?php if (!$rows): ?>No registrations yet.<?php endif ?>
<?php foreach ($rows as $r): ?>
<li><small>#<?= $r['id'] ?></small><span><?= esc($r['name']) ?></span><span><?= esc($r['course']) ?></span>
<a href="?edit=<?= $r['id'] ?>">Edit</a>
<form method="post"><input type="hidden" name="token" value="<?= $_SESSION['token'] ?>">
<input type="hidden" name="id" value="<?= $r['id'] ?>"><button name="delete" class="remove">Delete</button></form></li>
<?php endforeach ?></ul></main></html>
