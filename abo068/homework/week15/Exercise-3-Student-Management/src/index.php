<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';

$pdo = db();

$stats = $pdo->query(
    'SELECT
        COUNT(*) AS total,
        COUNT(DISTINCT program) AS programs,
        COALESCE(AVG(gpa), 0) AS avg_gpa,
        COALESCE(SUM(gpa >= 3.50), 0) AS high_achievers
     FROM students'
)->fetch();

$q = trim((string) ($_GET['q'] ?? ''));

$sql = 'SELECT * FROM students';
$params = [];

if ($q !== '') {
    $sql .= ' WHERE student_number LIKE ?
                 OR full_name LIKE ?
                 OR email LIKE ?
                 OR phone LIKE ?
                 OR program LIKE ?';
    $like = '%' . $q . '%';
    $params = [$like, $like, $like, $like, $like];
}

$sql .= ' ORDER BY created_at DESC, id DESC';
$statement = $pdo->prepare($sql);
$statement->execute($params);
$students = $statement->fetchAll();

$formattedAverage = number_format((float) $stats['avg_gpa'], 2);
$hasSearch = $q !== '';

$pageTitle = 'Students';
$eyebrow = 'Student records';
$activeNav = 'students';
$studentCount = (int) $stats['total'];

require __DIR__ . '/partials/header.php';
?>

<section class="stats-grid" aria-label="Student statistics">
  <article class="stat-card">
    <div class="stat-top">
      <span class="stat-icon stat-icon-teal"><?= icon('students', 20) ?></span>
      <span class="stat-label">Total students</span>
    </div>
    <strong class="stat-value"><?= (int) $stats['total'] ?></strong>
    <span class="stat-foot">Active records in the database</span>
  </article>

  <article class="stat-card">
    <div class="stat-top">
      <span class="stat-icon stat-icon-indigo"><?= icon('book', 20) ?></span>
      <span class="stat-label">Programs</span>
    </div>
    <strong class="stat-value"><?= (int) $stats['programs'] ?></strong>
    <span class="stat-foot">Distinct degree programs</span>
  </article>

  <article class="stat-card">
    <div class="stat-top">
      <span class="stat-icon stat-icon-amber"><?= icon('chart', 20) ?></span>
      <span class="stat-label">Average GPA</span>
    </div>
    <strong class="stat-value"><?= e($formattedAverage) ?></strong>
    <span class="stat-foot">Across all registered students</span>
  </article>

  <article class="stat-card">
    <div class="stat-top">
      <span class="stat-icon stat-icon-rose"><?= icon('award', 20) ?></span>
      <span class="stat-label">GPA 3.50+</span>
    </div>
    <strong class="stat-value"><?= (int) $stats['high_achievers'] ?></strong>
    <span class="stat-foot">Students on the honours track</span>
  </article>
</section>

<section class="panel" aria-labelledby="recordsTitle">
  <div class="panel-header">
    <div>
      <p class="panel-eyebrow">Directory</p>
      <h2 id="recordsTitle">Registered students</h2>
      <p class="panel-subtitle">
        <?php if ($hasSearch): ?>
          <?= count($students) ?> result<?= count($students) === 1 ? '' : 's' ?> for &ldquo;<?= e($q) ?>&rdquo;
        <?php else: ?>
          Browse, search, or update the student directory.
        <?php endif; ?>
      </p>
    </div>
    <a class="button button-primary" href="form.php">
      <?= icon('add', 18) ?>
      <span>Add student</span>
    </a>
  </div>

  <div class="panel-toolbar">
    <form class="search-form" method="get" action="index.php" role="search">
      <span class="search-icon" aria-hidden="true"><?= icon('search', 18) ?></span>
      <label class="sr-only" for="searchInput">Search students</label>
      <input
        type="search"
        id="searchInput"
        name="q"
        value="<?= e($q) ?>"
        placeholder="Search by name, ID, email, phone, or program..."
        autocomplete="off"
      >
      <?php if ($hasSearch): ?>
        <a class="search-clear" href="index.php" aria-label="Clear search">Clear</a>
      <?php endif; ?>
      <button class="search-submit" type="submit">Search</button>
    </form>
    <span class="record-count"><?= (int) $stats['total'] ?> record<?= (int) $stats['total'] === 1 ? '' : 's' ?> total</span>
  </div>

  <?php if (count($students) === 0): ?>
    <div class="empty-state">
      <span class="empty-icon"><?= icon('search', 28) ?></span>
      <h3><?= $hasSearch ? 'No matching students' : 'No students yet' ?></h3>
      <p>
        <?php if ($hasSearch): ?>
          Try a shorter search term, or clear the search to see the full directory.
        <?php else: ?>
          Add your first student record to start building the directory.
        <?php endif; ?>
      </p>
      <a class="button button-secondary" href="<?= $hasSearch ? 'index.php' : 'form.php' ?>">
        <?= $hasSearch ? 'Clear search' : 'Add a student' ?>
      </a>
    </div>
  <?php else: ?>
    <div class="table-wrap">
      <table class="students-table">
        <thead>
          <tr>
            <th scope="col">Student</th>
            <th scope="col">Program</th>
            <th scope="col">Contact</th>
            <th scope="col">GPA</th>
            <th scope="col"><span class="sr-only">Actions</span></th>
          </tr>
        </thead>
        <tbody>
          <?php foreach ($students as $student): ?>
            <?php
              $gpa = (float) $student['gpa'];
              $gpaClass = $gpa >= 3.50 ? 'gpa-high' : ($gpa >= 3.00 ? 'gpa-good' : 'gpa-base');
            ?>
            <tr>
              <td>
                <div class="student-cell">
                  <span class="avatar avatar-tone-<?= avatar_tone((int) $student['id']) ?>" aria-hidden="true">
                    <?= e(initials((string) $student['full_name'])) ?>
                  </span>
                  <div class="student-copy">
                    <a class="student-name" href="form.php?id=<?= (int) $student['id'] ?>"><?= e($student['full_name']) ?></a>
                    <span class="student-number"><?= e($student['student_number']) ?></span>
                  </div>
                </div>
              </td>
              <td>
                <span class="program-name"><?= e($student['program']) ?></span>
                <span class="year-badge"><?= e(year_label((int) $student['year_of_study'])) ?></span>
              </td>
              <td>
                <span class="contact-line"><?= icon('mail', 13) ?><?= e($student['email']) ?></span>
                <span class="contact-line contact-muted"><?= icon('phone', 13) ?><?= e($student['phone'] ?: 'No phone') ?></span>
              </td>
              <td>
                <span class="gpa-badge <?= $gpaClass ?>"><?= e(format_gpa($student['gpa'])) ?></span>
              </td>
              <td>
                <div class="row-actions">
                  <a class="icon-button" href="form.php?id=<?= (int) $student['id'] ?>" title="Edit <?= e($student['full_name']) ?>" aria-label="Edit <?= e($student['full_name']) ?>">
                    <?= icon('edit', 17) ?>
                  </a>
                  <form class="inline-form" method="post" action="delete.php" data-confirm="Delete <?= e($student['full_name']) ?>'s record permanently?">
                    <input type="hidden" name="csrf" value="<?= e(csrf_token()) ?>">
                    <input type="hidden" name="id" value="<?= (int) $student['id'] ?>">
                    <button class="icon-button icon-button-danger" type="submit" title="Delete <?= e($student['full_name']) ?>" aria-label="Delete <?= e($student['full_name']) ?>">
                      <?= icon('trash', 17) ?>
                    </button>
                  </form>
                </div>
              </td>
            </tr>
          <?php endforeach; ?>
        </tbody>
      </table>
    </div>
  <?php endif; ?>
</section>

<?php require __DIR__ . '/partials/footer.php'; ?>
