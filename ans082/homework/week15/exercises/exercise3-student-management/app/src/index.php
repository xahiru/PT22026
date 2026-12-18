<?php
declare(strict_types=1);
require __DIR__ . '/config.php';

$q = trim((string) ($_GET['q'] ?? ''));
if ($q !== '') {
    $stmt = db()->prepare(
        'SELECT * FROM students
         WHERE full_name LIKE :q OR student_id LIKE :q OR email LIKE :q OR course LIKE :q
         ORDER BY id'
    );
    $stmt->execute([':q' => '%' . $q . '%']);
} else {
    $stmt = db()->query('SELECT * FROM students ORDER BY id');
}
$students = $stmt->fetchAll();
$total = (int) db()->query('SELECT COUNT(*) FROM students')->fetchColumn();

$pageTitle = 'Students';
require __DIR__ . '/header.php';
?>
<h1>Registered students <span class="count"><?= $total ?></span></h1>

<form method="get" class="search">
  <input name="q" value="<?= h($q) ?>" placeholder="Search name, ID, email or course">
  <button class="btn" type="submit">Search</button>
  <?php if ($q !== ''): ?><a class="btn ghost" href="index.php">Clear</a><?php endif; ?>
  <a class="btn" href="add.php">+ Add student</a>
</form>

<?php if (!$students): ?>
  <p class="empty">No students found. <a href="add.php">Add the first one.</a></p>
<?php else: ?>
<table>
  <thead>
    <tr><th>#</th><th>Student ID</th><th>Name</th><th>Email</th><th>Course</th><th>Year</th><th>Actions</th></tr>
  </thead>
  <tbody>
  <?php foreach ($students as $s): ?>
    <tr>
      <td><?= (int) $s['id'] ?></td>
      <td><?= h($s['student_id']) ?></td>
      <td><?= h($s['full_name']) ?></td>
      <td><?= h($s['email']) ?></td>
      <td><?= h($s['course']) ?></td>
      <td><?= (int) $s['year_of_study'] ?></td>
      <td class="row-actions">
        <a class="btn small" href="edit.php?id=<?= (int) $s['id'] ?>">Edit</a>
        <form method="post" action="delete.php" onsubmit="return confirm('Delete this student?');">
          <input type="hidden" name="csrf" value="<?= h(csrf_token()) ?>">
          <input type="hidden" name="id" value="<?= (int) $s['id'] ?>">
          <button class="btn small danger" type="submit">Delete</button>
        </form>
      </td>
    </tr>
  <?php endforeach; ?>
  </tbody>
</table>
<?php endif; ?>
<?php require __DIR__ . '/footer.php'; ?>
