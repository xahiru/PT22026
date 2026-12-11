<?php
require 'config.php';
$id = (int)($_GET['id'] ?? $_POST['id'] ?? 0);

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $stmt = $conn->prepare("UPDATE students SET name = ?, email = ?, course = ? WHERE id = ?");
    $stmt->execute([trim($_POST['name']), trim($_POST['email']), trim($_POST['course']), $id]);
    header('Location: index.php');
    exit;
}

$stmt = $conn->prepare("SELECT * FROM students WHERE id = ?");
$stmt->execute([$id]);
$student = $stmt->fetch(PDO::FETCH_ASSOC);
if (!$student) {
    header('Location: index.php');
    exit;
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Edit Student</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="container">
  <h1>Edit Student</h1>
  <form method="post">
    <input type="hidden" name="id" value="<?= (int)$student['id'] ?>">
    <label>Name</label>
    <input type="text" name="name" value="<?= htmlspecialchars($student['name']) ?>" required>
    <label>Email</label>
    <input type="email" name="email" value="<?= htmlspecialchars($student['email']) ?>" required>
    <label>Course</label>
    <input type="text" name="course" value="<?= htmlspecialchars($student['course']) ?>" required>
    <br><br>
    <button type="submit">Update</button>
    <a class="btn" href="index.php">Cancel</a>
  </form>
</div>
</body>
</html>