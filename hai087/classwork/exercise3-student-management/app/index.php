<?php
require 'config.php';
$students = $conn->query("SELECT * FROM students ORDER BY id DESC")->fetchAll(PDO::FETCH_ASSOC);
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Student Management System</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="container">
  <h1>Student Management System</h1>
  <a class="btn" href="add.php">Add Student</a>
  <table>
    <tr><th>ID</th><th>Name</th><th>Email</th><th>Course</th><th>Actions</th></tr>
    <?php foreach ($students as $s): ?>
      <tr>
        <td><?= (int)$s['id'] ?></td>
        <td><?= htmlspecialchars($s['name']) ?></td>
        <td><?= htmlspecialchars($s['email']) ?></td>
        <td><?= htmlspecialchars($s['course']) ?></td>
        <td>
          <a class="btn" href="edit.php?id=<?= (int)$s['id'] ?>">Edit</a>
          <form class="inline" method="post" action="delete.php" onsubmit="return confirm('Delete this student?');">
            <input type="hidden" name="id" value="<?= (int)$s['id'] ?>">
            <button class="danger" type="submit">Delete</button>
          </form>
        </td>
      </tr>
    <?php endforeach; ?>
    <?php if (!$students): ?>
      <tr><td colspan="5">No students registered yet.</td></tr>
    <?php endif; ?>
  </table>
</div>
</body>
</html>