<?php
require 'config.php';
require 'validate.php';

$id = (int)($_GET['id'] ?? $_POST['id'] ?? 0);
$stmt = $pdo->prepare('SELECT * FROM students WHERE id = ?');
$stmt->execute([$id]);
$student = $stmt->fetch();

if (!$student) {
    http_response_code(404);
    include 'header.php';
    echo '<p>Student not found. <a href="index.php">Back to the list.</a></p>';
    include 'footer.php';
    exit;
}

$errors = [];
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    [$student, $errors] = read_student_input();
    if (!$errors) {
        try {
            $upd = $pdo->prepare('UPDATE students SET full_name = ?, email = ?, major = ?, year_of_study = ? WHERE id = ?');
            $upd->execute([$student['full_name'], $student['email'], $student['major'], $student['year_of_study'], $id]);
            header('Location: index.php?msg=' . urlencode('Student updated.'));
            exit;
        } catch (PDOException $e) {
            $errors[] = ($e->errorInfo[1] ?? 0) == 1062 ? 'Another student already uses this email.' : 'Could not update the student.';
        }
    }
}
include 'header.php';
?>
<h2>Edit student #<?= $id ?></h2>
<form method="post">
  <input type="hidden" name="id" value="<?= $id ?>">
  <?php include 'form_fields.php'; ?>
  <button type="submit">Save changes</button>
  <a class="cancel" href="index.php">Cancel</a>
</form>
<?php include 'footer.php'; ?>
