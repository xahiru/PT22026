<?php
declare(strict_types=1);

$flash = get_flash();
$activeNav = $activeNav ?? 'students';
$eyebrow = $eyebrow ?? 'Student records';
$studentCount = $studentCount ?? null;
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="CampusDesk student management system built with PHP, MySQL, and Docker Compose.">
  <meta name="theme-color" content="#0d1b2a">
  <title><?= e($pageTitle) ?> &middot; <?= e(APP_NAME) ?></title>
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <a class="skip-link" href="#main">Skip to main content</a>

  <div class="app-shell">
    <div class="sidebar-backdrop" id="sidebarBackdrop" hidden></div>

    <aside class="sidebar" id="sidebar" aria-label="Sidebar">
      <a class="sidebar-brand" href="index.php">
        <span class="brand-sign" aria-hidden="true">CD</span>
        <span class="brand-copy">
          <strong>CampusDesk</strong>
          <small>Student records</small>
        </span>
      </a>

      <nav class="sidebar-nav" aria-label="Main navigation">
        <span class="nav-label">Workspace</span>
        <a href="index.php" class="nav-link <?= $activeNav === 'students' ? 'active' : '' ?>" <?= $activeNav === 'students' ? 'aria-current="page"' : '' ?>>
          <?= icon('students') ?>
          <span>Students</span>
          <?php if ($studentCount !== null): ?>
            <span class="nav-badge"><?= (int) $studentCount ?></span>
          <?php endif; ?>
        </a>
        <a href="form.php" class="nav-link <?= $activeNav === 'add' ? 'active' : '' ?>" <?= $activeNav === 'add' ? 'aria-current="page"' : '' ?>>
          <?= icon('add') ?>
          <span>Add student</span>
        </a>
      </nav>

      <div class="sidebar-note">
        <span class="sidebar-note-icon"><?= icon('book', 17) ?></span>
        <div>
          <strong>Built with Docker</strong>
          <p>PHP/Apache and MySQL run as separate containers on one Compose network.</p>
        </div>
      </div>

      <div class="sidebar-bottom">
        <div class="db-state">
          <span class="status-dot"></span>
          <span>MySQL connected</span>
        </div>
        <div class="sidebar-profile">
          <span class="avatar avatar-admin" aria-hidden="true">OA</span>
          <span class="sidebar-profile-copy">
            <strong>Ossama Abouaazza</strong>
            <small>Administrator</small>
          </span>
        </div>
      </div>
    </aside>

    <div class="app-main">
      <header class="topbar">
        <button class="menu-button" id="menuToggle" type="button" aria-label="Open navigation" aria-controls="sidebar" aria-expanded="false">
          <?= icon('menu', 21) ?>
        </button>

        <div class="topbar-heading">
          <p class="topbar-eyebrow"><?= e($eyebrow) ?></p>
          <h1><?= e($pageTitle) ?></h1>
        </div>

        <div class="topbar-meta">
          <span class="term-chip">Academic year 2026 / 27</span>
          <span class="avatar avatar-admin" aria-hidden="true">OA</span>
        </div>
      </header>

      <?php if ($flash): ?>
        <div class="flash flash-<?= e($flash['type']) ?>" role="status">
          <span class="flash-icon"><?= icon($flash['type'] === 'success' ? 'check' : 'alert', 17) ?></span>
          <span class="flash-message"><?= e($flash['message']) ?></span>
          <button class="flash-close" type="button" aria-label="Dismiss message">&times;</button>
        </div>
      <?php endif; ?>

      <main class="content" id="main">
