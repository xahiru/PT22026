<?php
// Reads and validates student form input. Returns [data, errors].
function read_student_input() {
    $data = [
        'full_name'     => trim($_POST['full_name'] ?? ''),
        'email'         => trim($_POST['email'] ?? ''),
        'major'         => trim($_POST['major'] ?? ''),
        'year_of_study' => (int)($_POST['year_of_study'] ?? 0),
    ];
    $errors = [];
    if ($data['full_name'] === '') $errors[] = 'Enter the full name.';
    if (!filter_var($data['email'], FILTER_VALIDATE_EMAIL)) $errors[] = 'Enter a valid email address.';
    if ($data['major'] === '') $errors[] = 'Enter the major.';
    if ($data['year_of_study'] < 1 || $data['year_of_study'] > 6) $errors[] = 'Choose a year of study from 1 to 6.';
    return [$data, $errors];
}
