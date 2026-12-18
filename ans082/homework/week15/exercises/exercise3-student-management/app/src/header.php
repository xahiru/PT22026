<?php
// Page header. Set $pageTitle before including.
$flash = pull_flash();
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title><?= h($pageTitle ?? 'Student Management System') ?></title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top">
  <div class="wrap bar">
    <a class="brand" href="index.php">Student Management System</a>
    <nav>
      <a href="index.php">Students</a>
      <a href="add.php">Add student</a>
      <a href="health.php">DB status</a>
    </nav>
  </div>
</header>
<main class="wrap">
<?php if ($flash): ?>
  <p class="msg <?= h($flash['type']) ?>"><?= h($flash['text']) ?></p>
<?php endif; ?>
