<?php
declare(strict_types=1);

function e(?string $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES, 'UTF-8');
}

function redirect(string $location): never
{
    header('Location: ' . $location);
    exit;
}

/**
 * Returns the flash message selected by the ?msg= query parameter.
 *
 * @return array{0: string, 1: string}|null Message text and alert type.
 */
function getFlash(): ?array
{
    $messages = [
        'added' => ['Student added successfully.', 'success'],
        'updated' => ['Student updated successfully.', 'success'],
        'deleted' => ['Student deleted successfully.', 'success'],
        'notfound' => ['Student not found.', 'error'],
    ];

    $key = (string) ($_GET['msg'] ?? '');

    return $messages[$key] ?? null;
}
