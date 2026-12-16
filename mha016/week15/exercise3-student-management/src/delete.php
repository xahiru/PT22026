<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

start_session();

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    flash('error', 'Delete requests must be submitted from the student list.');
    redirect('index.php');
}

$id = positive_int($_POST['id'] ?? null);

if ($id === null) {
    flash('error', 'Invalid student ID.');
    redirect('index.php');
}

try {
    $student = find_student($id);

    if ($student === null) {
        flash('error', 'The requested student record could not be found.');
        redirect('index.php');
    }

    $statement = db()->prepare('DELETE FROM students WHERE id = ?');
    $statement->bind_param('i', $id);
    $statement->execute();
    $statement->close();

    flash('success', 'Student "' . $student['full_name'] . '" was deleted successfully.');
} catch (Throwable $exception) {
    render_db_error($exception);
}

redirect('index.php');
