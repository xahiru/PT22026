<?php
$db = new PDO(
    'mysql:host=' . getenv('DB_HOST') . ';dbname=' . getenv('DB_NAME') . ';charset=utf8mb4',
    getenv('DB_USER'),
    getenv('DB_PASSWORD'),
    [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
);

function escape($value) {
    return htmlspecialchars($value, ENT_QUOTES, 'UTF-8');
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';
    $id = (int) ($_POST['id'] ?? 0);

    if ($action === 'delete') {
        $db->prepare('DELETE FROM students WHERE id = ?')->execute([$id]);
    } elseif ($action === 'add' || $action === 'update') {
        $name = trim($_POST['name'] ?? '');
        $email = trim($_POST['email'] ?? '');

        if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
            http_response_code(400);
            exit('Enter a name and a valid email address.');
        }

        if ($action === 'add') {
            $db->prepare('INSERT INTO students (name, email) VALUES (?, ?)')
               ->execute([$name, $email]);
        } else {
            $db->prepare('UPDATE students SET name = ?, email = ? WHERE id = ?')
               ->execute([$name, $email, $id]);
        }
    }

    header('Location: /');
    exit;
}

$students = $db->query('SELECT id, name, email FROM students ORDER BY id')->fetchAll();
?>
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Student Management System</title>
<h1>Student Management System</h1>
<h2>Add a student</h2>
<form method="post">
  <label>Name <input name="name" required maxlength="100"></label>
  <label>Email <input name="email" type="email" required maxlength="150"></label>
  <button name="action" value="add">Add student</button>
</form>

<h2>Registered students</h2>
<?php foreach ($students as $student): ?>
  <form method="post">
    <input type="hidden" name="id" value="<?= (int) $student['id'] ?>">
    <label>Name <input name="name" required maxlength="100"
      value="<?= escape($student['name']) ?>"></label>
    <label>Email <input name="email" type="email" required maxlength="150"
      value="<?= escape($student['email']) ?>"></label>
    <button name="action" value="update">Save changes</button>
    <button name="action" value="delete" formnovalidate>Delete</button>
  </form>
<?php endforeach; ?>
</html>