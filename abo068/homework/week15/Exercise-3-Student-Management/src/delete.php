<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    set_flash('error', 'Delete requests must be sent from the student directory.');
    header('Location: index.php');
    exit;
}

if (!csrf_is_valid($_POST['csrf'] ?? null)) {
    set_flash('error', 'Your session token expired. Please reload the page and try again.');
    header('Location: index.php');
    exit;
}

$id = filter_var($_POST['id'] ?? null, FILTER_VALIDATE_INT);

if ($id === false || $id < 1) {
    set_flash('error', 'Invalid student record.');
    header('Location: index.php');
    exit;
}

try {
    $pdo = db();

    $lookup = $pdo->prepare('SELECT full_name FROM students WHERE id = ?');
    $lookup->execute([$id]);
    $name = $lookup->fetchColumn();

    if ($name === false) {
        set_flash('error', 'That student record could not be found.');
    } else {
        $delete = $pdo->prepare('DELETE FROM students WHERE id = ?');
        $delete->execute([$id]);
        set_flash('success', $name . ' was removed from the student directory.');
    }
} catch (PDOException $exception) {
    set_flash('error', 'The record could not be deleted. Please try again.');
}

header('Location: index.php');
exit;
