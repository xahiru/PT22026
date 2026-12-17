<?php
require 'db.php';

$errors = [];
$form = ['student_number' => '', 'full_name' => '', 'email' => '', 'major' => ''];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    [$form, $errors] = validate($_POST);
    if (!$errors) {
        try {
            $stmt = $pdo->prepare('INSERT INTO students (student_number, full_name, email, major) VALUES (?, ?, ?, ?)');
            $stmt->execute([$form['student_number'], $form['full_name'], $form['email'], $form['major']]);
            header('Location: index.php?msg=added');
            exit;
        } catch (PDOException $e) {
            $errors[] = $e->getCode() === '23000'
                ? 'That student number already exists.'
                : 'Could not save the student.';
        }
    }
}

$students = $pdo->query('SELECT * FROM students ORDER BY id DESC')->fetchAll();
$version = $pdo->query('SELECT VERSION()')->fetchColumn();
$messages = ['added' => 'Student added.', 'updated' => 'Student updated.', 'deleted' => 'Student deleted.'];
$msg = $messages[$_GET['msg'] ?? ''] ?? '';
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Student Management System</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header>
    <h1>Student Management System</h1>
    <p class="status">PHP connected to MySQL <?= e($version) ?> at host <strong><?= e(getenv('DB_HOST') ?: 'db') ?></strong></p>
  </header>

  <main>
    <?php if ($msg): ?><p class="notice"><?= e($msg) ?></p><?php endif; ?>

    <section class="card">
      <h2>Add a student</h2>
      <?php foreach ($errors as $err): ?><p class="error"><?= e($err) ?></p><?php endforeach; ?>
      <form method="post" class="grid">
        <label>Student number
          <input name="student_number" maxlength="20" required value="<?= e($form['student_number']) ?>">
        </label>
        <label>Full name
          <input name="full_name" maxlength="100" required value="<?= e($form['full_name']) ?>">
        </label>
        <label>Email
          <input type="email" name="email" maxlength="100" required value="<?= e($form['email']) ?>">
        </label>
        <label>Major
          <input name="major" maxlength="100" required value="<?= e($form['major']) ?>">
        </label>
        <button type="submit">Add student</button>
      </form>
    </section>

    <section class="card">
      <h2>Registered students (<?= count($students) ?>)</h2>
      <?php if (!$students): ?>
        <p>No students yet. Add the first one above.</p>
      <?php else: ?>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Number</th><th>Name</th><th>Email</th><th>Major</th><th>Actions</th></tr>
          </thead>
          <tbody>
          <?php foreach ($students as $s): ?>
            <tr>
              <td><?= e($s['student_number']) ?></td>
              <td><?= e($s['full_name']) ?></td>
              <td><?= e($s['email']) ?></td>
              <td><?= e($s['major']) ?></td>
              <td class="actions">
                <a class="btn" href="edit.php?id=<?= (int)$s['id'] ?>">Edit</a>
                <form method="post" action="delete.php" onsubmit="return confirm('Delete this student?');">
                  <input type="hidden" name="id" value="<?= (int)$s['id'] ?>">
                  <button type="submit" class="danger">Delete</button>
                </form>
              </td>
            </tr>
          <?php endforeach; ?>
          </tbody>
        </table>
      </div>
      <?php endif; ?>
    </section>
  </main>
</body>
</html>
