<?php
require 'db.php';
$students = db()->query('SELECT * FROM students ORDER BY id')->fetchAll();
$messages = ['added' => 'Student added.', 'updated' => 'Student updated.', 'deleted' => 'Student deleted.'];
$message = $messages[$_GET['msg'] ?? ''] ?? '';
require 'header.php';
?>
<h1>Registered students (<?= count($students) ?>)</h1>
<?php if ($message): ?><p class="notice"><?= $message ?></p><?php endif; ?>

<?php if (!$students): ?>
  <p>No students yet. Use "Add student" to register the first one.</p>
<?php else: ?>
  <div class="table-wrap">
  <table>
    <thead><tr><th>Student ID</th><th>Name</th><th>Email</th><th>Major</th><th>Actions</th></tr></thead>
    <tbody>
    <?php foreach ($students as $s): ?>
      <tr>
        <td><?= e($s['student_no']) ?></td>
        <td><?= e($s['full_name']) ?></td>
        <td><?= e($s['email']) ?></td>
        <td><?= e($s['major']) ?></td>
        <td class="actions">
          <a href="form.php?id=<?= $s['id'] ?>">Edit</a>
          <form method="post" action="delete.php" onsubmit="return confirm('Delete this student?')">
            <input type="hidden" name="id" value="<?= $s['id'] ?>">
            <button type="submit">Delete</button>
          </form>
        </td>
      </tr>
    <?php endforeach; ?>
    </tbody>
  </table>
  </div>
<?php endif; ?>
</main>
</body>
</html>
