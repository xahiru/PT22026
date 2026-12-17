<?php
require 'db.php';

$id = (int)($_GET['id'] ?? $_POST['id'] ?? 0);
$stmt = $pdo->prepare('SELECT * FROM students WHERE id = ?');
$stmt->execute([$id]);
$student = $stmt->fetch();
if (!$student) {
    http_response_code(404);
    die('Student not found. <a href="index.php">Back</a>');
}

$errors = [];
$form = $student;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    [$form, $errors] = validate($_POST);
    if (!$errors) {
        try {
            $upd = $pdo->prepare('UPDATE students SET student_number = ?, full_name = ?, email = ?, major = ? WHERE id = ?');
            $upd->execute([$form['student_number'], $form['full_name'], $form['email'], $form['major'], $id]);
            header('Location: index.php?msg=updated');
            exit;
        } catch (PDOException $e) {
            $errors[] = $e->getCode() === '23000'
                ? 'That student number already exists.'
                : 'Could not update the student.';
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Edit student</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header><h1>Edit student</h1></header>
  <main>
    <section class="card">
      <?php foreach ($errors as $err): ?><p class="error"><?= e($err) ?></p><?php endforeach; ?>
      <form method="post" class="grid">
        <input type="hidden" name="id" value="<?= (int)$id ?>">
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
        <div class="actions">
          <button type="submit">Save changes</button>
          <a class="btn" href="index.php">Cancel</a>
        </div>
      </form>
    </section>
  </main>
</body>
</html>
