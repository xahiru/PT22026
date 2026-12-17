
<?php
$host = getenv('DB_HOST') ?: 'db';
$dbname = getenv('DB_NAME') ?: 'student_db';
$username = getenv('DB_USER') ?: 'student_user';
$password = getenv('DB_PASSWORD') ?: 'student_pass';

try {
    $pdo = new PDO(
        "mysql:host=$host;dbname=$dbname;charset=utf8mb4",
        $username,
        $password,
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
    );

    $pdo->exec("
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) NOT NULL,
            department VARCHAR(100) NOT NULL
        )
    ");
} catch (PDOException $e) {
    die("Database connection failed: " . htmlspecialchars($e->getMessage()));
}

// Add or update student
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';

    if ($action === 'add' || $action === 'update') {
        $name = trim($_POST['name'] ?? '');
        $email = trim($_POST['email'] ?? '');
        $department = trim($_POST['department'] ?? '');

        if (
            $name !== '' &&
            filter_var($email, FILTER_VALIDATE_EMAIL) &&
            $department !== ''
        ) {
            if ($action === 'add') {
                $stmt = $pdo->prepare(
                    "INSERT INTO students (name, email, department)
                     VALUES (?, ?, ?)"
                );
                $stmt->execute([$name, $email, $department]);

                header("Location: index.php?message=added", true, 303);
                exit;
            } else {
                $id = (int)($_POST['id'] ?? 0);

                $stmt = $pdo->prepare(
                    "UPDATE students
                     SET name=?, email=?, department=?
                     WHERE id=?"
                );
                $stmt->execute([$name, $email, $department, $id]);

                header("Location: index.php?message=updated", true, 303);
                exit;
            }
        }
    }

    // Delete student
    if ($action === 'delete') {
        $id = (int)($_POST['id'] ?? 0);

        $stmt = $pdo->prepare(
            "DELETE FROM students WHERE id=?"
        );
        $stmt->execute([$id]);

        header("Location: index.php?message=deleted", true, 303);
        exit;
    }
}

// Load student for editing
$editStudent = null;

if (isset($_GET['edit'])) {
    $stmt = $pdo->prepare(
        "SELECT * FROM students WHERE id=?"
    );
    $stmt->execute([(int)$_GET['edit']]);
    $editStudent = $stmt->fetch();
}

// Get all students
$students = $pdo->query(
    "SELECT * FROM students ORDER BY id DESC"
)->fetchAll();

function e($value) {
    return htmlspecialchars((string)$value, ENT_QUOTES, 'UTF-8');
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Management System</title>

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f6f9;
            margin: 0;
            padding: 30px;
            color: #333;
        }

        .container {
            max-width: 950px;
            margin: auto;
        }

        h1 {
            text-align: center;
            color: #243b55;
        }

        .card {
            background: white;
            padding: 25px;
            margin: 20px 0;
            border-radius: 8px;
        }

        input {
            width: 100%;
            padding: 11px;
            margin: 8px 0 15px;
            box-sizing: border-box;
            border: 1px solid #ccc;
            border-radius: 5px;
        }

        button, .edit {
            padding: 9px 15px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            text-decoration: none;
            color: white;
            background: #286090;
        }

        .delete {
            background: #c0392b;
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }

        th {
            background: #243b55;
            color: white;
        }

        .message {
            color: green;
            margin-bottom: 15px;
        }

        .actions {
            display: flex;
            gap: 6px;
        }
    </style>
</head>

<body>

<div class="container">

    <h1>Student Management System</h1>

    <div class="card">
        <h2><?= $editStudent ? 'Update Student' : 'Add New Student' ?></h2>

        <?php if (isset($_GET['message'])): ?>
            <p class="message">
                Student <?= e($_GET['message']) ?> successfully.
            </p>
        <?php endif; ?>

        <form method="POST">
            <input
                type="hidden"
                name="action"
                value="<?= $editStudent ? 'update' : 'add' ?>"
            >

            <?php if ($editStudent): ?>
                <input
                    type="hidden"
                    name="id"
                    value="<?= e($editStudent['id']) ?>"
                >
            <?php endif; ?>

            <label>Student Name</label>
            <input
                type="text"
                name="name"
                required
                value="<?= e($editStudent['name'] ?? '') ?>"
            >

            <label>Email</label>
            <input
                type="email"
                name="email"
                required
                value="<?= e($editStudent['email'] ?? '') ?>"
            >

            <label>Department</label>
            <input
                type="text"
                name="department"
                required
                value="<?= e($editStudent['department'] ?? '') ?>"
            >

            <button type="submit">
                <?= $editStudent ? 'Update Student' : 'Add Student' ?>
            </button>

            <?php if ($editStudent): ?>
                <a href="index.php">Cancel</a>
            <?php endif; ?>
        </form>
    </div>

    <div class="card">
        <h2>Registered Students</h2>

        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Department</th>
                    <th>Actions</th>
                </tr>
            </thead>

            <tbody>
                <?php foreach ($students as $student): ?>
                    <tr>
                        <td><?= e($student['id']) ?></td>
                        <td><?= e($student['name']) ?></td>
                        <td><?= e($student['email']) ?></td>
                        <td><?= e($student['department']) ?></td>

                        <td>
                            <div class="actions">
                                <a
                                    class="edit"
                                    href="?edit=<?= e($student['id']) ?>"
                                >
                                    Edit
                                </a>

                                <form method="POST">
                                    <input
                                        type="hidden"
                                        name="action"
                                        value="delete"
                                    >

                                    <input
                                        type="hidden"
                                        name="id"
                                        value="<?= e($student['id']) ?>"
                                    >

                                    <button class="delete" type="submit">
                                        Delete
                                    </button>
                                </form>
                            </div>
                        </td>
                    </tr>
                <?php endforeach; ?>

                <?php if (empty($students)): ?>
                    <tr>
                        <td colspan="5">
                            No students registered yet.
                        </td>
                    </tr>
                <?php endif; ?>
            </tbody>
        </table>
    </div>

</div>

</body>
</html>
