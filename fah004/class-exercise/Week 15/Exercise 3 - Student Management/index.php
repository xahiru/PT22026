
<?php
$host = "db";
$dbname = "student_db";
$username = "student_user";
$password = "student_pass";

try {
    $pdo = new PDO(
        "mysql:host=$host;dbname=$dbname;charset=utf8mb4",
        $username,
        $password
    );
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);

    $pdo->exec("
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) NOT NULL,
            course VARCHAR(100) NOT NULL
        )
    ");
} catch (PDOException $e) {
    die("Database connection failed: " . htmlspecialchars($e->getMessage()));
}

$message = "";

// Add or update a student
if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $name = trim($_POST["name"] ?? "");
    $email = trim($_POST["email"] ?? "");
    $course = trim($_POST["course"] ?? "");
    $id = (int)($_POST["id"] ?? 0);

    if ($name !== "" && filter_var($email, FILTER_VALIDATE_EMAIL) && $course !== "") {
        if ($id > 0) {
            $stmt = $pdo->prepare(
                "UPDATE students SET name=?, email=?, course=? WHERE id=?"
            );
            $stmt->execute([$name, $email, $course, $id]);
            $message = "Student updated successfully!";
        } else {
            $stmt = $pdo->prepare(
                "INSERT INTO students (name, email, course) VALUES (?, ?, ?)"
            );
            $stmt->execute([$name, $email, $course]);
            $message = "Student added successfully!";
        }
    } else {
        $message = "Please enter a valid name, email, and course.";
    }
}

// Delete a student
if (isset($_GET["delete"])) {
    $id = (int)$_GET["delete"];
    $stmt = $pdo->prepare("DELETE FROM students WHERE id=?");
    $stmt->execute([$id]);
    header("Location: index.php");
    exit;
}

// Get student for editing
$editStudent = null;
if (isset($_GET["edit"])) {
    $id = (int)$_GET["edit"];
    $stmt = $pdo->prepare("SELECT * FROM students WHERE id=?");
    $stmt->execute([$id]);
    $editStudent = $stmt->fetch(PDO::FETCH_ASSOC);
}

// Get all students
$students = $pdo->query("SELECT * FROM students ORDER BY id DESC")->fetchAll(PDO::FETCH_ASSOC);
?>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Management System</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            margin: 0;
            padding: 30px 15px;
            color: #1e293b;
        }
        .container {
            max-width: 950px;
            margin: auto;
        }
        h1 { text-align: center; color: #1d4ed8; }
        .subtitle { text-align: center; color: #64748b; }
        .panel {
            background: white;
            padding: 24px;
            margin-top: 24px;
            border-radius: 12px;
            box-shadow: 0 3px 12px #00000010;
        }
        input {
            width: 100%;
            padding: 12px;
            margin: 8px 0 15px;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
        }
        button, .button {
            display: inline-block;
            padding: 10px 16px;
            background: #2563eb;
            color: white;
            border: 0;
            border-radius: 6px;
            text-decoration: none;
            cursor: pointer;
        }
        .cancel { background: #64748b; }
        .delete { background: #dc2626; }
        .edit { background: #0f766e; }
        .message {
            padding: 12px;
            background: #dcfce7;
            color: #166534;
            border-radius: 6px;
        }
        .table-wrap { overflow-x: auto; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }
        th { background: #eff6ff; }
        .actions { display: flex; gap: 6px; }
    </style>
</head>
<body>
<div class="container">
    <h1>Student Management System</h1>
    <p class="subtitle">Manage student records using PHP, MySQL and Docker</p>

    <div class="panel">
        <h2><?= $editStudent ? "Update Student" : "Add New Student" ?></h2>

        <?php if ($message): ?>
            <p class="message"><?= htmlspecialchars($message) ?></p>
        <?php endif; ?>

        <form method="POST">
            <input type="hidden" name="id"
                value="<?= htmlspecialchars((string)($editStudent["id"] ?? "")) ?>">

            <label>Student Name</label>
            <input type="text" name="name" required
                value="<?= htmlspecialchars($editStudent["name"] ?? "") ?>"
                placeholder="Enter student name">

            <label>Email Address</label>
            <input type="email" name="email" required
                value="<?= htmlspecialchars($editStudent["email"] ?? "") ?>"
                placeholder="Enter email address">

            <label>Course</label>
            <input type="text" name="course" required
                value="<?= htmlspecialchars($editStudent["course"] ?? "") ?>"
                placeholder="Enter course">

            <button type="submit">
                <?= $editStudent ? "Update Student" : "Add Student" ?>
            </button>

            <?php if ($editStudent): ?>
                <a href="index.php" class="button cancel">Cancel</a>
            <?php endif; ?>
        </form>
    </div>

    <div class="panel">
        <h2>Registered Students (<?= count($students) ?>)</h2>

        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Course</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                <?php if (count($students) === 0): ?>
                    <tr>
                        <td colspan="5">No students registered yet.</td>
                    </tr>
                <?php else: ?>
                    <?php foreach ($students as $student): ?>
                        <tr>
                            <td><?= htmlspecialchars((string)$student["id"]) ?></td>
                            <td><?= htmlspecialchars($student["name"]) ?></td>
                            <td><?= htmlspecialchars($student["email"]) ?></td>
                            <td><?= htmlspecialchars($student["course"]) ?></td>
                            <td>
                                <div class="actions">
                                    <a class="button edit"
                                       href="?edit=<?= (int)$student["id"] ?>">Edit</a>
                                    <a class="button delete"
                                       href="?delete=<?= (int)$student["id"] ?>"
                                       onclick="return confirm('Delete this student?')">
                                        Delete
                                    </a>
                                </div>
                            </td>
                        </tr>
                    <?php endforeach; ?>
                <?php endif; ?>
                </tbody>
            </table>
        </div>
    </div>
</div>
</body>
</html>
