<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';
require_once __DIR__ . '/functions.php';

$pdo = getPDO();

$name = '';
$email = '';
$phone = '';
$course = '';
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
            $stmt = $pdo->prepare(
                'INSERT INTO students (name, email, phone, course) VALUES (:name, :email, :phone, :course)'
            );
            $stmt->execute([
                ':name' => $name,
                ':email' => $email,
                ':phone' => $phone !== '' ? $phone : null,
                ':course' => $course,
            ]);

            redirect('index.php?msg=added');
        } catch (PDOException $exception) {
            if ($exception->getCode() === '23000') {
                $error = 'A student with this email already exists.';
            } else {
                $error = 'Unable to save the student. Please try again.';
            }
        }
    }
}

$pageTitle = 'Add Student | Student Management System';
$heading = 'Add Student';
$subheading = 'Enter the student details below.';
$showAddButton = false;

require __DIR__ . '/header.php';
?>

<?php if ($error !== ''): ?>
  <div class="alert alert-error" role="alert"><?= e($error) ?></div>
<?php endif; ?>

<form class="card form-card" method="post" action="add.php">
  <div class="form-grid">
    <div class="field">
      <label for="name">Full name <span class="required">*</span></label>
      <input id="name" name="name" type="text" maxlength="120" value="<?= e($name) ?>" placeholder="e.g. Aisha Al-Harbi" required autofocus>
    </div>

    <div class="field">
      <label for="email">Email <span class="required">*</span></label>
      <input id="email" name="email" type="email" maxlength="160" value="<?= e($email) ?>" placeholder="student@example.com" required>
    </div>

    <div class="field">
      <label for="phone">Phone</label>
      <input id="phone" name="phone" type="text" maxlength="40" value="<?= e($phone) ?>" placeholder="+86 138 0000 0000">
    </div>

    <div class="field">
      <label for="course">Course <span class="required">*</span></label>
      <input id="course" name="course" type="text" maxlength="120" value="<?= e($course) ?>" list="course-list" placeholder="e.g. Computer Science" required>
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
    <button class="btn btn-primary" type="submit">Save student</button>
    <a class="btn btn-ghost" href="index.php">Cancel</a>
  </div>
</form>

<?php require __DIR__ . '/footer.php'; ?>
