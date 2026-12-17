<?php
require 'config.php';
$students = $pdo->query('SELECT * FROM students ORDER BY id')->fetchAll();
include 'header.php';
?>
<h2>Registered students (<?= count($students) ?>)</h2>

<?php if (isset($_GET['msg'])): ?>
  <p class="notice"><?= h($_GET['msg']) ?></p>
<?php endif; ?>

<?php if (!$students): ?>
  <p>No students yet. <a href="add.php">Add the first student.</a></p>
<?php else: ?>
<table>
  <thead>
    <tr><th>ID</th><th>Name</th><th>Email</th><th>Major</th><th>Year</th><th>Actions</th></tr>
  </thead>
  <tbody>
  <?php foreach ($students as $s): ?>
    <tr>
      <td><?= h($s['id']) ?></td>
      <td><?= h($s['full_name']) ?></td>
      <td><?= h($s['email']) ?></td>
      <td><?= h($s['major']) ?></td>
      <td><?= h($s['year_of_study']) ?></td>
      <td class="actions">
        <a href="edit.php?id=<?= (int)$s['id'] ?>">Edit</a>
        <form method="post" action="delete.php" onsubmit="return confirm('Delete this student?');">
          <input type="hidden" name="id" value="<?= (int)$s['id'] ?>">
          <button type="submit" class="danger">Delete</button>
        </form>
      </td>
    </tr>
  <?php endforeach; ?>
  </tbody>
</table>
<?php endif; ?>
<?php include 'footer.php'; ?>
