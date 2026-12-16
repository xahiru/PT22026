<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';
require_once __DIR__ . '/functions.php';

$pdo = getPDO();
$id = (int) ($_GET['id'] ?? 0);

if ($id <= 0) {
    redirect('index.php?msg=notfound');
}

$stmt = $pdo->prepare('SELECT id, name, email, phone, course FROM students WHERE id = :id');
$stmt->execute([':id' => $id]);
$student = $stmt->fetch();

if (!$student) {
    redirect('index.php?msg=notfound');
}

$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = trim((string) ($_POST['name'] ?? ''));
    $email = strtolower(trim((string) ($_POST['email'] ?? '')));
    $phone = trim((string) ($_POST['phone'] ?? ''));
    $course = trim((string) ($_POST['course'] ?? ''));

    if ($name === '' || $email === '' || $course === '') {
        $error = 'Name, email and course are required.';
    } elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $error = 'Please enter a valid email address.';
    } else {
        try {
            $update = $pdo->prepare(
                'UPDATE students SET name = :name, email = :email, phone = :phone, course = :course WHERE id = :id'
            );
            $update->execute([
                ':name' => $name,
                ':email' => $email,
                ':phone' => $phone !== '' ? $phone : null,
                ':course' => $course,
                ':id' => $id,
            ]);

            redirect('index.php?msg=updated');
        } catch (PDOException $exception) {
            if ($exception->getCode() === '23000') {
                $error = 'Another student already uses this email address.';
            } else {
                $error = 'Unable to update the student. Please try again.';
            }
        }
    }

    $student['name'] = $name;
    $student['email'] = $email;
    $student['phone'] = $phone;
    $student['course'] = $course;
}

$pageTitle = 'Edit Student | Student Management System';
$heading = 'Edit Student';
$subheading = 'Update the student details and save the changes.';
$showAddButton = false;

require __DIR__ . '/header.php';
?>

<?php if ($error !== ''): ?>
  <div class="alert alert-error" role="alert"><?= e($error) ?></div>
<?php endif; ?>

<form class="card form-card" method="post" action="edit.php?id=<?= (int) $id ?>">
  <div class="form-grid">
    <div class="field">
      <label for="name">Full name <span class="required">*</span></label>
      <input id="name" name="name" type="text" maxlength="120" value="<?= e($student['name']) ?>" required autofocus>
    </div>

    <div class="field">
      <label for="email">Email <span class="required">*</span></label>
      <input id="email" name="email" type="email" maxlength="160" value="<?= e($student['email']) ?>" required>
    </div>

    <div class="field">
      <label for="phone">Phone</label>
      <input id="phone" name="phone" type="text" maxlength="40" value="<?= e($student['phone'] ?? '') ?>">
    </div>

    <div class="field">
      <label for="course">Course <span class="required">*</span></label>
      <input id="course" name="course" type="text" maxlength="120" value="<?= e($student['course']) ?>" list="course-list" required>
      <datalist id="course-list">
        <option value="Computer Science"></option>
        <option value="Software Engineering"></option>
        <option value="Data Science"></option>
        <option value="Information Systems"></option>
        <option value="Cybersecurity"></option>
      </datalist>
    </div>
  </div>

  <div class="form-actions">
    <button class="btn btn-primary" type="submit">Save changes</button>
    <a class="btn btn-ghost" href="index.php">Cancel</a>
  </div>
</form>

<?php require __DIR__ . '/footer.php'; ?>
