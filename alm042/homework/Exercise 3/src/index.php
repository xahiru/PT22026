<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';
require_once __DIR__ . '/functions.php';

$pdo = getPDO();
$q = trim((string) ($_GET['q'] ?? ''));

$sql = 'SELECT id, name, email, phone, course, created_at FROM students';
$params = [];

if ($q !== '') {
    $sql .= ' WHERE name LIKE :q OR email LIKE :q OR course LIKE :q';
    $params[':q'] = '%' . $q . '%';
}

$sql .= ' ORDER BY id DESC';
$stmt = $pdo->prepare($sql);
$stmt->execute($params);
$students = $stmt->fetchAll();

$total = (int) $pdo->query('SELECT COUNT(*) FROM students')->fetchColumn();
$courseCount = (int) $pdo->query('SELECT COUNT(DISTINCT course) FROM students')->fetchColumn();

$pageTitle = 'Students | Student Management System';
$heading = 'Student Management System';
$subheading = 'View, search, add, edit and delete student records.';
$showAddButton = true;

require __DIR__ . '/header.php';
?>

<section class="stats" aria-label="Student overview">
  <div class="stat">
    <span class="stat-label">Total students</span>
    <strong><?= $total ?></strong>
    <span class="stat-hint">records in MySQL</span>
  </div>
  <div class="stat">
    <span class="stat-label">Courses</span>
    <strong><?= $courseCount ?></strong>
    <span class="stat-hint">distinct courses</span>
  </div>
  <div class="stat">
    <span class="stat-label">Storage</span>
    <strong class="stat-text">MySQL 8.0</strong>
    <span class="stat-hint">persistent volume</span>
  </div>
</section>

<form class="toolbar" method="get" action="index.php" role="search">
  <input
    type="search"
    name="q"
    value="<?= e($q) ?>"
    placeholder="Search by name, email or course..."
    aria-label="Search students"
  >
  <button class="btn btn-dark" type="submit">Search</button>
  <?php if ($q !== ''): ?>
    <a class="btn btn-ghost" href="index.php">Clear</a>
  <?php endif; ?>
</form>

<section class="card table-card">
  <?php if ($students): ?>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Student</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Course</th>
            <th class="actions-col">Actions</th>
          </tr>
        </thead>
        <tbody>
          <?php foreach ($students as $student): ?>
            <tr>
              <td class="id-cell">#<?= (int) $student['id'] ?></td>
              <td><strong><?= e($student['name']) ?></strong></td>
              <td><?= e($student['email']) ?></td>
              <td class="muted"><?= e($student['phone'] ?: '—') ?></td>
              <td><span class="badge"><?= e($student['course']) ?></span></td>
              <td class="actions">
                <a class="btn btn-sm btn-edit" href="edit.php?id=<?= (int) $student['id'] ?>">Edit</a>
                <form method="post" action="delete.php" onsubmit="return confirm('Delete this student?');">
                  <input type="hidden" name="id" value="<?= (int) $student['id'] ?>">
                  <button class="btn btn-sm btn-danger" type="submit">Delete</button>
                </form>
              </td>
            </tr>
          <?php endforeach; ?>
        </tbody>
      </table>
    </div>
  <?php else: ?>
    <div class="empty">
      <h2>No students found</h2>
      <p>
        <?= $q !== '' ? 'Try a different search term.' : 'Add the first student record to get started.' ?>
      </p>
      <?php if ($q !== ''): ?>
        <a class="btn btn-primary" href="index.php">Show all students</a>
      <?php else: ?>
        <a class="btn btn-primary" href="add.php">+ Add student</a>
      <?php endif; ?>
    </div>
  <?php endif; ?>
</section>

<?php require __DIR__ . '/footer.php'; ?>
