<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

start_session();

try {
    $connection = db();

    $students = [];
    $result = $connection->query(
        'SELECT id, full_name, email, phone, major, year_of_study, created_at FROM students ORDER BY id DESC'
    );

    while ($row = $result->fetch_assoc()) {
        $students[] = $row;
    }
    $result->free();

    $statsResult = $connection->query(
        'SELECT COUNT(*) AS total_students,
                COUNT(DISTINCT major) AS total_majors,
                COALESCE(SUM(year_of_study = 1), 0) AS first_year_students
         FROM students'
    );
    $stats = $statsResult->fetch_assoc();
    $statsResult->free();
} catch (Throwable $exception) {
    render_db_error($exception);
}

$totalStudents = (int) ($stats['total_students'] ?? 0);
$totalMajors = (int) ($stats['total_majors'] ?? 0);
$firstYearStudents = (int) ($stats['first_year_students'] ?? 0);
$studentCount = count($students);

render_header('Students', 'students');
?>
<section class="page-head">
    <div>
        <p class="eyebrow">Dashboard</p>
        <h1>Student Directory</h1>
        <p class="page-subtitle">View, add, update, and remove student records stored in the MySQL database.</p>
    </div>
    <a class="btn btn-primary" href="add.php">Add Student</a>
</section>

<section class="stats-grid" aria-label="Student statistics">
    <article class="stat-card">
        <p class="stat-label">Total Students</p>
        <p class="stat-value"><?= $totalStudents ?></p>
        <p class="stat-note">Registered in the system</p>
    </article>
    <article class="stat-card stat-card-teal">
        <p class="stat-label">Degree Programs</p>
        <p class="stat-value"><?= $totalMajors ?></p>
        <p class="stat-note">Distinct majors represented</p>
    </article>
    <article class="stat-card stat-card-amber">
        <p class="stat-label">First-Year Students</p>
        <p class="stat-value"><?= $firstYearStudents ?></p>
        <p class="stat-note">Currently in year one</p>
    </article>
</section>

<section class="card table-card">
    <div class="card-head">
        <h2 class="card-title">Registered Students</h2>
        <span class="badge badge-count"><?= $studentCount ?> record<?= $studentCount === 1 ? '' : 's' ?></span>
    </div>

    <?php if ($students === []): ?>
        <div class="empty-state">
            <h3 class="empty-title">No students yet</h3>
            <p class="empty-text">Add the first student record to start building the directory.</p>
            <a class="btn btn-primary" href="add.php">Add Student</a>
        </div>
    <?php else: ?>
        <div class="table-scroll">
            <table>
                <thead>
                <tr>
                    <th scope="col">Student</th>
                    <th scope="col">Email</th>
                    <th scope="col">Phone</th>
                    <th scope="col">Major</th>
                    <th scope="col">Year</th>
                    <th scope="col">Registered</th>
                    <th scope="col" class="actions-cell">Actions</th>
                </tr>
                </thead>
                <tbody>
                <?php foreach ($students as $student): ?>
                    <tr>
                        <td>
                            <span class="student-name"><?= e($student['full_name']) ?></span>
                            <span class="student-id">ID #<?= (int) $student['id'] ?></span>
                        </td>
                        <td>
                            <a class="email-link" href="mailto:<?= e($student['email']) ?>"><?= e($student['email']) ?></a>
                        </td>
                        <td class="nowrap"><?= e($student['phone']) ?></td>
                        <td><?= e($student['major']) ?></td>
                        <td><span class="badge badge-year">Year <?= (int) $student['year_of_study'] ?></span></td>
                        <td class="nowrap"><?= e(date('M j, Y', strtotime((string) $student['created_at']))) ?></td>
                        <td class="actions-cell">
                            <div class="row-actions">
                                <a class="btn btn-sm btn-secondary" href="edit.php?id=<?= (int) $student['id'] ?>">Edit</a>
                                <form method="post" action="delete.php" class="inline-form" onsubmit="return confirm('Are you sure you want to delete this student? This action cannot be undone.');">
                                    <input type="hidden" name="id" value="<?= (int) $student['id'] ?>">
                                    <button type="submit" class="btn btn-sm btn-danger">Delete</button>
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
<?php
render_footer();
