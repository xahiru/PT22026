<?php

declare(strict_types=1);

// Database configuration
$dbHost = getenv('DB_HOST') ?: 'db';
$dbName = getenv('DB_NAME') ?: 'student_db';
$dbUser = getenv('DB_USER') ?: 'student_user';
$dbPass = getenv('DB_PASSWORD') ?: 'student_password';

$pdo = null;

// Connect to MySQL with retries
for ($attempt = 1; $attempt <= 20; $attempt++) {
    try {
        $dsn = "mysql:host=$dbHost;dbname=$dbName;charset=utf8mb4";

        $pdo = new PDO($dsn, $dbUser, $dbPass, [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false
        ]);

        break;

    } catch (PDOException $e) {
        if ($attempt === 20) {
            http_response_code(500);
            exit("Database connection failed. Please check the Docker services.");
        }

        sleep(2);
    }
}


// Create students table
$pdo->exec("
    CREATE TABLE IF NOT EXISTS students (
        id INT AUTO_INCREMENT PRIMARY KEY,
        full_name VARCHAR(150) NOT NULL,
        email VARCHAR(150) NOT NULL,
        course VARCHAR(100) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
");


// HTML output safety function
function e(string $value): string {
    return htmlspecialchars($value, ENT_QUOTES, 'UTF-8');
}


// Handle Add and Update
if ($_SERVER['REQUEST_METHOD'] === 'POST' &&
    ($_POST['action'] ?? '') === 'save') {

    $id = (int)($_POST['id'] ?? 0);
    $name = trim($_POST['full_name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $course = trim($_POST['course'] ?? '');

    if (
        $name !== '' &&
        filter_var($email, FILTER_VALIDATE_EMAIL) &&
        $course !== ''
    ) {

        if ($id > 0) {

            $stmt = $pdo->prepare("
                UPDATE students
                SET full_name = ?, email = ?, course = ?
                WHERE id = ?
            ");

            $stmt->execute([$name, $email, $course, $id]);

        } else {

            $stmt = $pdo->prepare("
                INSERT INTO students (full_name, email, course)
                VALUES (?, ?, ?)
            ");

            $stmt->execute([$name, $email, $course]);
        }

        header("Location: index.php");
        exit;
    }
}


// Handle Delete
if ($_SERVER['REQUEST_METHOD'] === 'POST' &&
    ($_POST['action'] ?? '') === 'delete') {

    $id = (int)($_POST['id'] ?? 0);

    if ($id > 0) {
        $stmt = $pdo->prepare("DELETE FROM students WHERE id = ?");
        $stmt->execute([$id]);
    }

    header("Location: index.php");
    exit;
}


// Get student information for editing
$editStudent = null;

if (isset($_GET['edit'])) {

    $stmt = $pdo->prepare("SELECT * FROM students WHERE id = ?");
    $stmt->execute([(int)$_GET['edit']]);

    $editStudent = $stmt->fetch() ?: null;
}


// Get all students
$students = $pdo->query("
    SELECT * FROM students ORDER BY id DESC
")->fetchAll();

?>

<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Student Management System</title>

    <style>

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
        }

        header {
            background: #14213d;
            color: white;
            padding: 25px;
            text-align: center;
        }

        header h1 {
            margin: 0;
        }

        header p {
            color: #cbd5e1;
        }

        .container {
            max-width: 1050px;
            margin: 40px auto;
            padding: 20px;
        }

        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 25px;
            box-shadow: 0 3px 12px rgba(0,0,0,0.05);
        }

        h2 {
            margin-top: 0;
            color: #14213d;
        }

        input {
            width: 100%;
            padding: 12px;
            margin: 8px 0 18px;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
        }

        button, .edit-btn {
            background: #2563eb;
            color: white;
            padding: 10px 18px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            text-decoration: none;
        }

        .delete-btn {
            background: #dc2626;
        }

        .cancel-btn {
            color: #475569;
            margin-left: 10px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        th, td {
            padding: 14px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }

        th {
            background: #eaf0f8;
        }

        .actions {
            display: flex;
            gap: 8px;
            align-items: center;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #64748b;
        }

        @media (max-width: 650px) {
            .container {
                padding: 10px;
            }

            .card {
                overflow-x: auto;
            }

            table {
                min-width: 600px;
            }
        }

    </style>

</head>

<body>

<header>

    <h1>Student Management System</h1>

    <p>PHP, MySQL and Docker Compose</p>

</header>


<main class="container">

    <section class="card">

        <h2>
            <?= $editStudent ? 'Update Student' : 'Add New Student' ?>
        </h2>

        <form method="POST">

            <input type="hidden" name="action" value="save">

            <input
                type="hidden"
                name="id"
                value="<?= e((string)($editStudent['id'] ?? '')) ?>"
            >

            <label>Full Name</label>

            <input
                type="text"
                name="full_name"
                placeholder="Enter student name"
                value="<?= e($editStudent['full_name'] ?? '') ?>"
                required
            >

            <label>Email Address</label>

            <input
                type="email"
                name="email"
                placeholder="Enter email address"
                value="<?= e($editStudent['email'] ?? '') ?>"
                required
            >

            <label>Course</label>

            <input
                type="text"
                name="course"
                placeholder="Enter course name"
                value="<?= e($editStudent['course'] ?? '') ?>"
                required
            >

            <button type="submit">
                <?= $editStudent ? 'Update Student' : 'Add Student' ?>
            </button>

            <?php if ($editStudent): ?>

                <a href="index.php" class="cancel-btn">
                    Cancel
                </a>

            <?php endif; ?>

        </form>

    </section>


    <section class="card">

        <h2>Registered Students</h2>

        <table>

            <thead>

                <tr>
                    <th>ID</th>
                    <th>Full Name</th>
                    <th>Email</th>
                    <th>Course</th>
                    <th>Actions</th>
                </tr>

            </thead>

            <tbody>

                <?php if (count($students) > 0): ?>

                    <?php foreach ($students as $student): ?>

                        <tr>

                            <td><?= e((string)$student['id']) ?></td>

                            <td><?= e($student['full_name']) ?></td>

                            <td><?= e($student['email']) ?></td>

                            <td><?= e($student['course']) ?></td>

                            <td>

                                <div class="actions">

                                    <a
                                        class="edit-btn"
                                        href="?edit=<?= e((string)$student['id']) ?>"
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
                                            value="<?= e((string)$student['id']) ?>"
                                        >

                                        <button
                                            type="submit"
                                            class="delete-btn"
                                            onclick="return confirm('Delete this student?')"
                                        >
                                            Delete
                                        </button>

                                    </form>

                                </div>

                            </td>

                        </tr>

                    <?php endforeach; ?>

                <?php else: ?>

                    <tr>
                        <td colspan="5">
                            No students registered yet.
                        </td>
                    </tr>

                <?php endif; ?>

            </tbody>

        </table>

    </section>

</main>


<footer>

    <p>
        Professional Training – Intermediate Level | 2026
    </p>

    <p>
        Student Management System
    </p>

</footer>

</body>

</html>