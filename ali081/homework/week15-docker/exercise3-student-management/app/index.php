<?php
session_start();

// Connect to the MySQL database
$host = getenv('DB_HOST') ?: 'db';
$dbname = getenv('DB_NAME') ?: 'student_management';
$username = getenv('DB_USER');
$password = getenv('DB_PASSWORD');

try {
    $pdo = new PDO(
        "mysql:host=$host;dbname=$dbname;charset=utf8mb4",
        $username,
        $password,
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false
        ]
    );
} catch (PDOException $e) {
    http_response_code(503);
    exit("Database unavailable. Please try again.");
}

// Prevent unsafe HTML output
function escape($value) {
    return htmlspecialchars(
        (string)$value,
        ENT_QUOTES,
        'UTF-8'
    );
}

// Generate a security token
if (empty($_SESSION['csrf'])) {
    $_SESSION['csrf'] = bin2hex(random_bytes(32));
}

$error = '';
$message = $_SESSION['message'] ?? '';
unset($_SESSION['message']);

// CREATE, UPDATE and DELETE
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';

    try {
        if (!hash_equals(
            $_SESSION['csrf'],
            $_POST['csrf'] ?? ''
        )) {
            throw new RuntimeException(
                'Invalid security token. Refresh the page.'
            );
        }

        if ($action === 'delete') {
            $id = filter_var(
                $_POST['id'] ?? '',
                FILTER_VALIDATE_INT
            );

            if (!$id || $id < 1) {
                throw new RuntimeException('Invalid student ID.');
            }

            $stmt = $pdo->prepare(
                "DELETE FROM students WHERE id = ?"
            );

            $stmt->execute([$id]);

            $_SESSION['message'] =
                'Student deleted successfully.';

        } elseif ($action === 'add' || $action === 'update') {

            $number = trim($_POST['student_number'] ?? '');
            $name = trim($_POST['full_name'] ?? '');
            $email = trim($_POST['email'] ?? '');
            $major = trim($_POST['major'] ?? '');

            $year = filter_var(
                $_POST['year_level'] ?? '',
                FILTER_VALIDATE_INT
            );

            if (
                $number === '' ||
                $name === '' ||
                $major === '' ||
                !filter_var($email, FILTER_VALIDATE_EMAIL) ||
                !$year || $year < 1 || $year > 4 ||
                strlen($number) > 30 ||
                strlen($name) > 100 ||
                strlen($email) > 150 ||
                strlen($major) > 100
            ) {
                throw new RuntimeException(
                    'Please enter valid student information.'
                );
            }

            if ($action === 'add') {
                $stmt = $pdo->prepare(
                    "INSERT INTO students
                    (student_number, full_name, email,
                     major, year_level)
                    VALUES (?, ?, ?, ?, ?)"
                );

                $stmt->execute([
                    $number, $name, $email, $major, $year
                ]);

                $_SESSION['message'] =
                    'Student registered successfully.';

            } else {
                $id = filter_var(
                    $_POST['id'] ?? '',
                    FILTER_VALIDATE_INT
                );

                if (!$id || $id < 1) {
                    throw new RuntimeException(
                        'Invalid student ID.'
                    );
                }

                $stmt = $pdo->prepare(
                    "UPDATE students
                    SET student_number = ?,
                        full_name = ?,
                        email = ?,
                        major = ?,
                        year_level = ?
                    WHERE id = ?"
                );

                $stmt->execute([
                    $number, $name, $email,
                    $major, $year, $id
                ]);

                $_SESSION['message'] =
                    'Student updated successfully.';
            }

        } else {
            throw new RuntimeException('Invalid action.');
        }

        header('Location: index.php');
        exit;

    } catch (PDOException $e) {
        $error = $e->getCode() === '23000'
            ? 'This student number already exists.'
            : 'Database operation failed.';
    } catch (RuntimeException $e) {
        $error = $e->getMessage();
    }
}

// Load a student for editing
$editing = null;

if (isset($_GET['edit'])) {
    $stmt = $pdo->prepare(
        "SELECT * FROM students WHERE id = ?"
    );

    $stmt->execute([(int)$_GET['edit']]);
    $editing = $stmt->fetch() ?: null;
}

// Search and READ student records
$search = trim($_GET['search'] ?? '');

if ($search !== '') {
    $term = '%' . $search . '%';

    $stmt = $pdo->prepare(
        "SELECT * FROM students
        WHERE full_name LIKE ?
           OR student_number LIKE ?
           OR major LIKE ?
        ORDER BY id DESC"
    );

    $stmt->execute([$term, $term, $term]);
    $students = $stmt->fetchAll();

} else {
    $students = $pdo->query(
        "SELECT * FROM students ORDER BY id DESC"
    )->fetchAll();
}

// Dashboard statistics
$stats = $pdo->query(
    "SELECT
        COUNT(*) AS total,
        COUNT(DISTINCT major) AS majors,
        COUNT(DISTINCT year_level) AS years
     FROM students"
)->fetch();

?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">
    <title>StudentHub | Student Management</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

<header class="header">
    <div class="brand">StudentHub</div>
    <span>Academic Management System</span>
</header>

<main class="container">

    <section class="hero">
        <span class="status">● Database Connected</span>
        <h1>Student Management</h1>
        <p>Register, organize and manage student records.</p>
    </section>

    <section class="stats">
        <div class="card">
            <p>Total Students</p>
            <strong><?= escape($stats['total']) ?></strong>
        </div>

        <div class="card">
            <p>Academic Majors</p>
            <strong><?= escape($stats['majors']) ?></strong>
        </div>

        <div class="card">
            <p>Year Levels</p>
            <strong><?= escape($stats['years']) ?></strong>
        </div>
    </section>

    <?php if ($message): ?>
        <div class="alert success" role="status">
            <?= escape($message) ?>
        </div>
    <?php endif; ?>

    <?php if ($error): ?>
        <div class="alert error" role="alert">
            <?= escape($error) ?>
        </div>
    <?php endif; ?>

    <section class="card form-card">

        <h2><?= $editing ? 'Edit Student' : 'Register Student' ?></h2>

        <form method="POST">

            <input type="hidden" name="csrf"
                   value="<?= escape($_SESSION['csrf']) ?>">

            <input type="hidden" name="action"
                   value="<?= $editing ? 'update' : 'add' ?>">

            <?php if ($editing): ?>
                <input type="hidden" name="id"
                       value="<?= escape($editing['id']) ?>">
            <?php endif; ?>

            <div class="form-grid">

                <label>
                    Student Number
                    <input type="text" name="student_number"
                           maxlength="30"
                           placeholder="STU001" required
                           value="<?= escape($editing['student_number'] ?? '') ?>">
                </label>

                <label>
                    Full Name
                    <input type="text" name="full_name"
                           maxlength="100"
                           placeholder="Student full name" required
                           value="<?= escape($editing['full_name'] ?? '') ?>">
                </label>

                <label>
                    Email
                    <input type="email" name="email"
                           maxlength="150"
                           placeholder="student@example.com" required
                           value="<?= escape($editing['email'] ?? '') ?>">
                </label>

                <label>
                    Academic Major
                    <input type="text" name="major"
                           maxlength="100"
                           placeholder="Software Engineering" required
                           value="<?= escape($editing['major'] ?? '') ?>">
                </label>

                <label>
                    Year Level
                    <select name="year_level" required>
                        <?php for ($i = 1; $i <= 4; $i++): ?>
                            <option value="<?= $i ?>"
                                <?= (int)($editing['year_level'] ?? 1) === $i
                                    ? 'selected' : '' ?>>
                                Year <?= $i ?>
                            </option>
                        <?php endfor; ?>
                    </select>
                </label>

            </div>

            <div class="form-actions">
                <button class="primary" type="submit">
                    <?= $editing ? 'Save Changes' : '+ Add Student' ?>
                </button>

                <?php if ($editing): ?>
                    <a class="button secondary" href="index.php">
                        Cancel
                    </a>
                <?php endif; ?>
            </div>

        </form>
    </section>

    <section class="card">

        <div class="table-header">
            <h2>Registered Students</h2>

            <form method="GET" class="search-form">
                <input type="search" name="search"
                       placeholder="Search students..."
                       aria-label="Search students"
                       value="<?= escape($search) ?>">

                <button class="primary">Search</button>
                <a class="button secondary" href="index.php">
                    Reset
                </a>
            </form>
        </div>

        <div class="table-wrapper">
            <table>
                <thead>
                    <tr>
                        <th>Student ID</th>
                        <th>Full Name</th>
                        <th>Email</th>
                        <th>Major</th>
                        <th>Year</th>
                        <th>Actions</th>
                    </tr>
                </thead>

                <tbody>

                <?php foreach ($students as $student): ?>
                    <tr>
                        <td>
                            <?= escape($student['student_number']) ?>
                        </td>

                        <td><?= escape($student['full_name']) ?></td>

                        <td><?= escape($student['email']) ?></td>

                        <td><?= escape($student['major']) ?></td>

                        <td>
                            <span class="year-badge">
                                Year <?= escape($student['year_level']) ?>
                            </span>
                        </td>

                        <td>
                            <div class="actions">

                                <a class="button edit"
                                   href="?edit=<?= (int)$student['id'] ?>">
                                    Edit
                                </a>

                                <form method="POST"
                                      onsubmit="return confirm('Delete this student record?');">

                                    <input type="hidden" name="csrf"
                                           value="<?= escape($_SESSION['csrf']) ?>">

                                    <input type="hidden"
                                           name="action"
                                           value="delete">

                                    <input type="hidden" name="id"
                                           value="<?= (int)$student['id'] ?>">

                                    <button class="danger" type="submit">
                                        Delete
                                    </button>

                                </form>
                            </div>
                        </td>
                    </tr>
                <?php endforeach; ?>

                <?php if (!$students): ?>
                    <tr>
                        <td colspan="6" class="empty">
                            No student records found.
                        </td>
                    </tr>
                <?php endif; ?>

                </tbody>
            </table>
        </div>
    </section>

    <footer>
        <strong>Developed by Alizada Mohammad</strong>
        <p>Yunnan University — Software Engineering</p>
        <p>Professional Training | Week 15 | Exercise 3</p>
        <p>PHP · Apache · MySQL · Docker Compose</p>
    </footer>

</main>
</body>
</html>