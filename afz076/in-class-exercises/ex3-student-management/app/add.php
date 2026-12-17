<?php
require 'config.php';
require 'validate.php';

$student = ['full_name' => '', 'email' => '', 'major' => '', 'year_of_study' => 1];
$errors = [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    [$student, $errors] = read_student_input();
    if (!$errors) {
        try {
            $stmt = $pdo->prepare('INSERT INTO students (full_name, email, major, year_of_study) VALUES (?, ?, ?, ?)');
            $stmt->execute([$student['full_name'], $student['email'], $student['major'], $student['year_of_study']]);
            header('Location: index.php?msg=' . urlencode('Student added.'));
            exit;
        } catch (PDOException $e) {
            $errors[] = ($e->errorInfo[1] ?? 0) == 1062 ? 'A student with this email already exists.' : 'Could not save the student.';
        }
    }
}
include 'header.php';
?>
<h2>Add student</h2>
<form method="post">
  <?php include 'form_fields.php'; ?>
  <button type="submit">Save student</button>
</form>
<?php include 'footer.php'; ?>
