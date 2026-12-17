<?php
session_start();
$_SESSION['csrf'] ??= bin2hex(random_bytes(16));

$pdo = new PDO(
    sprintf('mysql:host=%s;dbname=%s;charset=utf8mb4', getenv('DB_HOST'), getenv('DB_NAME')),
    getenv('DB_USER'),
    getenv('DB_PASSWORD'),
    [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
);

function e($v) { return htmlspecialchars((string) $v, ENT_QUOTES, 'UTF-8'); }

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!hash_equals($_SESSION['csrf'], $_POST['csrf'] ?? '')) {
        http_response_code(403);
        exit('Invalid request');
    }
    $id = (int) ($_POST['id'] ?? 0);
    if (($_POST['action'] ?? '') === 'delete') {
        $pdo->prepare('DELETE FROM students WHERE id = ?')->execute([$id]);
    } else {
        $data = [trim($_POST['name'] ?? ''), trim($_POST['email'] ?? ''), trim($_POST['major'] ?? '')];
        if (in_array('', $data, true) || !filter_var($data[1], FILTER_VALIDATE_EMAIL)) {
            $error = 'Please fill all fields with valid values.';
        } elseif ($id) {
            $pdo->prepare('UPDATE students SET name = ?, email = ?, major = ? WHERE id = ?')->execute([...$data, $id]);
        } else {
            $pdo->prepare('INSERT INTO students (name, email, major) VALUES (?, ?, ?)')->execute($data);
        }
    }
    if (!$error) { header('Location: index.php'); exit; }
}

$edit = null;
if (isset($_GET['edit'])) {
    $st = $pdo->prepare('SELECT * FROM students WHERE id = ?');
    $st->execute([(int) $_GET['edit']]);
    $edit = $st->fetch() ?: null;
}
$students = $pdo->query('SELECT * FROM students ORDER BY id')->fetchAll();
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Student Management System</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 850px; margin: 2rem auto; padding: 0 1rem; }
  input, button { padding: .5rem; margin: .2rem; }
  table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
  th, td { border: 1px solid #ddd; padding: .5rem; text-align: left; }
  th { background: #1d4ed8; color: #fff; }
  td form { display: inline; }
</style>
</head>
<body>
<h1>Student Management System</h1>
<?php if ($error): ?><p style="color:#b91c1c"><?= e($error) ?></p><?php endif; ?>
<form method="post" action="index.php">
  <input type="hidden" name="csrf" value="<?= e($_SESSION['csrf']) ?>">
  <input type="hidden" name="id" value="<?= e($edit['id'] ?? '') ?>">
  <input name="name" placeholder="Name" required value="<?= e($edit['name'] ?? '') ?>">
  <input name="email" type="email" placeholder="Email" required value="<?= e($edit['email'] ?? '') ?>">
  <input name="major" placeholder="Major" required value="<?= e($edit['major'] ?? '') ?>">
  <button><?= $edit ? 'Update' : 'Add' ?> student</button>
  <?php if ($edit): ?><a href="index.php">Cancel</a><?php endif; ?>
</form>
<table>
  <tr><th>ID</th><th>Name</th><th>Email</th><th>Major</th><th>Actions</th></tr>
  <?php foreach ($students as $s): ?>
  <tr>
    <td><?= e($s['id']) ?></td><td><?= e($s['name']) ?></td><td><?= e($s['email']) ?></td><td><?= e($s['major']) ?></td>
    <td>
      <a href="?edit=<?= e($s['id']) ?>">Edit</a>
      <form method="post" action="index.php" onsubmit="return confirm('Delete this student?')">
        <input type="hidden" name="csrf" value="<?= e($_SESSION['csrf']) ?>">
        <input type="hidden" name="id" value="<?= e($s['id']) ?>">
        <button name="action" value="delete">Delete</button>
      </form>
    </td>
  </tr>
  <?php endforeach; ?>
</table>
</body>
</html>
