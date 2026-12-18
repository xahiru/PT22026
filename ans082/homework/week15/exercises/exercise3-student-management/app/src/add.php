<?php
declare(strict_types=1);
require __DIR__ . '/config.php';

$values = [];
$errors = [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    [$values, $errors] = validate_student($_POST);
    if (!$errors) {
        try {
            $stmt = db()->prepare(
                'INSERT INTO students (student_id, full_name, email, course, year_of_study)
                 VALUES (:student_id, :full_name, :email, :course, :year_of_study)'
            );
            $stmt->execute($values);
            flash('ok', 'Student "' . $values['full_name'] . '" was added.');
            redirect('index.php');
        } catch (PDOException $e) {
            if ($e->getCode() === '23000') { // duplicate student_id or email
                $errors[] = 'A student with this ID or email already exists.';
            } else {
                throw $e;
            }
        }
    }
}

$pageTitle = 'Add student';
$submitLabel = 'Save student';
require __DIR__ . '/header.php';
?>
<h1>Add student</h1>
<?php require __DIR__ . '/student_form.php'; ?>
<?php require __DIR__ . '/footer.php'; ?>
