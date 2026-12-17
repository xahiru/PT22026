<?php
require_once __DIR__ . '/functions.php';

$pageTitle = $pageTitle ?? 'Student Management System';
$heading = $heading ?? 'Student Management System';
$subheading = $subheading ?? '';
$showAddButton = $showAddButton ?? false;
$flash = $flash ?? getFlash();
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="A simple PHP and MySQL student management system.">
  <title><?= e($pageTitle) ?></title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="index.php" aria-label="Student Management home">
        <span class="brand-mark">SMS</span>
        <span class="brand-name">Student Management</span>
      </a>
      <nav class="topnav" aria-label="Primary navigation">
        <a href="index.php">Students</a>
      </nav>
    </div>
  </header>

  <main class="container page">
    <div class="page-head">
      <div>
        <p class="eyebrow">PHP + MySQL + Docker</p>
        <h1><?= e($heading) ?></h1>
        <?php if ($subheading !== ''): ?>
          <p class="subtitle"><?= e($subheading) ?></p>
        <?php endif; ?>
      </div>
      <?php if ($showAddButton): ?>
        <a class="btn btn-primary" href="add.php">+ Add student</a>
      <?php endif; ?>
    </div>

    <?php if ($flash !== null): ?>
      <div class="alert alert-<?= e($flash[1]) ?>" role="status"><?= e($flash[0]) ?></div>
    <?php endif; ?>
