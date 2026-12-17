<?php
require "db.php";

// Add a new student
if ($_SERVER["REQUEST_METHOD"] === "POST" && isset($_POST["add"])) {
    $stmt = $pdo->prepare("INSERT INTO students (name, email, major, year) VALUES (?, ?, ?, ?)");
    $stmt->execute([$_POST["name"], $_POST["email"], $_POST["major"], $_POST["year"]]);
    header("Location: index.php");
    exit;
}

$students = $pdo->query("SELECT * FROM students ORDER BY id DESC")->fetchAll(PDO::FETCH_ASSOC);
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Student Management System</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <div class="container">
    <h1>Student Management System</h1>

    <h2>Add New Student</h2>
    <form method="post" class="form">
      <input type="text" name="name" placeholder="Full name" required>
      <input type="email" name="email" placeholder="Email" required>
      <input type="text" name="major" placeholder="Major" required>
      <input type="number" name="year" placeholder="Year" min="1" max="5" required>
      <button type="submit" name="add">Add Student</button>
    </form>

    <h2>Registered Students</h2>
    <table>
      <tr>
        <th>ID</th><th>Name</th><th>Email</th><th>Major</th><th>Year</th><th>Action</th>
      </tr>
      <?php foreach ($students as $s): ?>
      <tr>
        <td><?= $s["id"] ?></td>
        <td><?= htmlspecialchars($s["name"]) ?></td>
        <td><?= htmlspecialchars($s["email"]) ?></td>
        <td><?= htmlspecialchars($s["major"]) ?></td>
        <td><?= $s["year"] ?></td>
        <td>
          <a class="link" href="edit.php?id=<?= $s["id"] ?>">Edit</a>
          <a class="link danger" href="delete.php?id=<?= $s["id"] ?>">Delete</a>
        </td>
      </tr>
      <?php endforeach; ?>
      <?php if (count($students) === 0): ?>
      <tr><td colspan="6">No students yet.</td></tr>
      <?php endif; ?>
    </table>
  </div>
</body>
</html>