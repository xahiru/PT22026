<?php
require "db.php";

$id = $_GET["id"] ?? null;

// Update the student record
if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $stmt = $pdo->prepare("UPDATE students SET name = ?, email = ?, major = ?, year = ? WHERE id = ?");
    $stmt->execute([$_POST["name"], $_POST["email"], $_POST["major"], $_POST["year"], $_POST["id"]]);
    header("Location: index.php");
    exit;
}

$stmt = $pdo->prepare("SELECT * FROM students WHERE id = ?");
$stmt->execute([$id]);
$s = $stmt->fetch(PDO::FETCH_ASSOC);

if (!$s) {
    die("Student not found.");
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
    <form method="post" class="form">
      <input type="hidden" name="id" value="<?= $s["id"] ?>">
      <input type="text" name="name" value="<?= htmlspecialchars($s["name"]) ?>" required>
      <input type="email" name="email" value="<?= htmlspecialchars($s["email"]) ?>" required>
      <input type="text" name="major" value="<?= htmlspecialchars($s["major"]) ?>" required>
      <input type="number" name="year" value="<?= $s["year"] ?>" min="1" max="5" required>
      <button type="submit">Save Changes</button>
    </form>
    <p><a class="link" href="index.php">&larr; Back to list</a></p>
  </div>
</body>
</html>