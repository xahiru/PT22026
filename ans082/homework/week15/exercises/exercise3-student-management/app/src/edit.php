<?php
declare(strict_types=1);
require __DIR__ . '/config.php';

$id = filter_var($_GET['id'] ?? $_POST['id'] ?? '', FILTER_VALIDATE_INT);
if (!$id) {
    flash('error', 'Invalid student.');
    redirect('index.php');
}

$stmt = db()->prepare('SELECT * FROM students WHERE id = :id');
$stmt->execute([':id' => $id]);
$student = $stmt->fetch();
if (!$student) {
    flash('error', 'Student not found.');
    redirect('index.php');
}

$values = $student;
$errors = [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    [$values, $errors] = validate_student($_POST);
    if (!$errors) {
        try {
            $upd = db()->prepare(
                'UPDATE students
                 SET student_id = :student_id, full_name = :full_name, email = :email,
                     course = :course, year_of_study = :year_of_study
                 WHERE id = :id'
            );
            $upd->execute($values + [':id' => $id]);
            flash('ok', 'Student "' . $values['full_name'] . '" was updated.');
            redirect('index.php');
        } catch (PDOException $e) {
            if ($e->getCode() === '23000') {
                $errors[] = 'Another student already uses this ID or email.';
            } else {
                throw $e;
            }
        }
    }
}

$pageTitle = 'Edit student';
$submitLabel = 'Update student';
require __DIR__ . '/header.php';
?>
<h1>Edit student #<?= (int) $id ?></h1>
<?php require __DIR__ . '/student_form.php'; ?>
<?php require __DIR__ . '/footer.php'; ?>
