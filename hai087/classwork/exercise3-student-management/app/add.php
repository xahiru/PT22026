<?php
require 'config.php';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $stmt = $conn->prepare("INSERT INTO students (name, email, course) VALUES (?, ?, ?)");
    $stmt->execute([trim($_POST['name']), trim($_POST['email']), trim($_POST['course'])]);
    header('Location: index.php');
    exit;
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Add Student</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="container">
  <h1>Add Student</h1>
  <form method="post">
    <label>Name</label>
    <input type="text" name="name" required>
    <label>Email</label>
    <input type="email" name="email" required>
    <label>Course</label>
    <input type="text" name="course" required>
    <br><br>
    <button type="submit">Save</button>
    <a class="btn" href="index.php">Cancel</a>
  </form>
</div>
</body>
</html>