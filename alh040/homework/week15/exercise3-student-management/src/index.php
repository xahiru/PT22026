<?php
require 'db.php';

$message = '';
$error = '';
$edit = null;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';
    $fields = [
        'student_no'    => trim($_POST['student_no'] ?? ''),
        'full_name'     => trim($_POST['full_name'] ?? ''),
        'email'         => trim($_POST['email'] ?? ''),
        'major'         => trim($_POST['major'] ?? ''),
        'year_of_study' => (int)($_POST['year_of_study'] ?? 1),
    ];
    try {
        if ($action === 'add' || $action === 'update') {
            if (in_array('', array_slice($fields, 0, 4), true)) {
                throw new Exception('Please fill in all fields.');
            }
            if (!filter_var($fields['email'], FILTER_VALIDATE_EMAIL)) {
                throw new Exception('Please enter a valid email address.');
            }
        }
        if ($action === 'add') {
            $stmt = $pdo->prepare('INSERT INTO students (student_no, full_name, email, major, year_of_study)
                                   VALUES (:student_no, :full_name, :email, :major, :year_of_study)');
            $stmt->execute($fields);
            $message = 'Student added.';
        } elseif ($action === 'update') {
            $fields['id'] = (int)$_POST['id'];
            $stmt = $pdo->prepare('UPDATE students SET student_no=:student_no, full_name=:full_name, email=:email,
                                   major=:major, year_of_study=:year_of_study WHERE id=:id');
            $stmt->execute($fields);
            $message = 'Student updated.';
        } elseif ($action === 'delete') {
            $stmt = $pdo->prepare('DELETE FROM students WHERE id = ?');
            $stmt->execute([(int)$_POST['id']]);
            $message = 'Student deleted.';
        }
    } catch (PDOException $ex) {
        $error = $ex->getCode() == 23000 ? 'That student number already exists.' : 'Database error: ' . $ex->getMessage();
    } catch (Exception $ex) {
        $error = $ex->getMessage();
    }
}

if (isset($_GET['edit'])) {
    $stmt = $pdo->prepare('SELECT * FROM students WHERE id = ?');
    $stmt->execute([(int)$_GET['edit']]);
    $edit = $stmt->fetch() ?: null;
}

$students = $pdo->query('SELECT * FROM students ORDER BY id')->fetchAll();
$dbInfo = $pdo->query('SELECT VERSION() AS v, @@hostname AS h')->fetch();
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Student Management System</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<header>
  <h1>Student Management System</h1>
  <p>PHP + MySQL with Docker Compose &middot; NEHAL_20243120040</p>
</header>
<main>
  <p class="db-status">Connected to MySQL <?= e($dbInfo['v']) ?> on host <strong><?= e(getenv('DB_HOST') ?: 'db') ?></strong>
     (container <?= e($dbInfo['h']) ?>) &middot; <?= count($students) ?> student(s)</p>

  <?php if ($message): ?><p class="msg ok"><?= e($message) ?></p><?php endif; ?>
  <?php if ($error): ?><p class="msg err"><?= e($error) ?></p><?php endif; ?>

  <section class="panel">
    <h2><?= $edit ? 'Update Student' : 'Add Student' ?></h2>
    <form method="post" action="index.php" class="form">
      <input type="hidden" name="action" value="<?= $edit ? 'update' : 'add' ?>">
      <?php if ($edit): ?><input type="hidden" name="id" value="<?= e($edit['id']) ?>"><?php endif; ?>
      <label>Student No. <input name="student_no" value="<?= e($edit['student_no'] ?? '') ?>" required></label>
      <label>Full Name <input name="full_name" value="<?= e($edit['full_name'] ?? '') ?>" required></label>
      <label>Email <input type="email" name="email" value="<?= e($edit['email'] ?? '') ?>" required></label>
      <label>Major <input name="major" value="<?= e($edit['major'] ?? '') ?>" required></label>
      <label>Year
        <select name="year_of_study">
          <?php for ($y = 1; $y <= 4; $y++): ?>
            <option value="<?= $y ?>" <?= (int)($edit['year_of_study'] ?? 1) === $y ? 'selected' : '' ?>><?= $y ?></option>
          <?php endfor; ?>
        </select>
      </label>
      <button type="submit"><?= $edit ? 'Save Changes' : 'Add Student' ?></button>
      <?php if ($edit): ?><a href="index.php" class="cancel">Cancel</a><?php endif; ?>
    </form>
  </section>

  <section class="panel">
    <h2>Registered Students</h2>
    <?php if (!$students): ?>
      <p>No students registered yet.</p>
    <?php else: ?>
    <table>
      <thead><tr><th>ID</th><th>Student No.</th><th>Full Name</th><th>Email</th><th>Major</th><th>Year</th><th>Actions</th></tr></thead>
      <tbody>
      <?php foreach ($students as $s): ?>
        <tr>
          <td><?= e($s['id']) ?></td>
          <td><?= e($s['student_no']) ?></td>
          <td><?= e($s['full_name']) ?></td>
          <td><?= e($s['email']) ?></td>
          <td><?= e($s['major']) ?></td>
          <td><?= e($s['year_of_study']) ?></td>
          <td class="actions">
            <a href="index.php?edit=<?= e($s['id']) ?>" class="edit">Edit</a>
            <form method="post" action="index.php" onsubmit="return confirm('Delete this student?');">
              <input type="hidden" name="action" value="delete">
              <input type="hidden" name="id" value="<?= e($s['id']) ?>">
              <button type="submit" class="delete">Delete</button>
            </form>
          </td>
        </tr>
      <?php endforeach; ?>
      </tbody>
    </table>
    <?php endif; ?>
  </section>
</main>
</body>
</html>
