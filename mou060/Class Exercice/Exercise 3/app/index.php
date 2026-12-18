<?php
// index.php - Main dashboard for Student Management System
// Handles: displaying students, creating, editing, and deleting students

require __DIR__ . '/config.php';

// Handle form submissions
$success_message = '';
$error_message = '';

// Handle Delete operation
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action']) && $_POST['action'] === 'delete') {
    $id = intval($_POST['student_id']);
    
    if ($id > 0) {
        try {
            $stmt = $pdo->prepare('DELETE FROM students WHERE id = ?');
            $stmt->execute([$id]);
            $success_message = "Student record deleted successfully.";
        } catch (PDOException $e) {
            $error_message = "Error deleting student: " . $e->getMessage();
        }
    } else {
        $error_message = "Invalid student ID.";
    }
}

// Handle form data for Create or Update
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action']) && $_POST['action'] === 'save') {
    // Validate inputs
    $full_name = trim($_POST['full_name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $age = intval($_POST['age'] ?? '0');
    $major = trim($_POST['major'] ?? '');

    // Validate required fields
    if (empty($full_name)) {
        $error_message = "Full name is required.";
    } elseif (empty($email)) {
        $error_message = "Email is required.";
    } elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $error_message = "Invalid email format.";
    } elseif ($age < 18 || $age > 100) {
        $error_message = "Age must be between 18 and 100.";
    } elseif (empty($major)) {
        $error_message = "Major is required.";
    } else {
        // Check if email already exists (for new student)
        if (isset($_POST['student_id']) && intval($_POST['student_id']) > 0) {
            // Update operation
            $stmt = $pdo->prepare('UPDATE students SET full_name = ?, email = ?, age = ?, major = ? WHERE id = ?');
            $stmt->execute([$full_name, $email, $age, $major, intval($_POST['student_id'])]);
            $success_message = "Student record updated successfully.";
        } else {
            // Create operation
            $stmt = $pdo->prepare('INSERT INTO students (full_name, email, age, major) VALUES (?, ?, ?, ?)');
            $stmt->execute([$full_name, $email, $age, $major]);
            $success_message = "Student added successfully.";
        }
    }
}

// Fetch all students with their registration date
try {
    $stmt = $pdo->query('SELECT id, full_name, email, age, major, created_at FROM students ORDER BY created_at DESC');
    $students = $stmt->fetchAll();
} catch (PDOException $e) {
    $error_message = "Error fetching students: " . $e->getMessage();
    $students = [];
}
?>

<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Management System</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/bootstrap/5.3.0/css/bootstrap.min.css">
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap">
    <style>
        :root {
            --primary: #4f46e5;
            --primary-dark: #4338ca;
            --secondary: #6b7280;
            --success: #10b981;
            --danger: #ef4444;
            --warning: #f59e0b;
            --light: #f8fafc;
            --dark: #1e293b;
            --light-gray: #f1f5f9;
        }

        * {
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            background-color: var(--light);
            margin: 0;
            min-height: 100vh;
        }

        .sidebar {
            min-height: 100vh;
            background: white;
            box-shadow: 2px 0 5px rgba(0,0,0,0.05);
        }

        .sidebar-brand {
            font-weight: 600;
            color: var(--dark);
            padding: 1rem 1.5rem;
            font-size: 1.25rem;
        }

        .sidebar-link {
            color: #64748b;
            text-decoration: none;
            padding: 0.75rem 1.5rem;
            display: block;
            border-left: 3px solid transparent;
            margin: 0.25rem 1rem;
            border-radius: 4px;
            transition: all 0.2s;
        }

        .sidebar-link:hover {
            color: var(--dark);
            background-color: var(--light-gray);
            border-left: 3px solid var(--primary);
        }

        .sidebar-link.active {
            color: var(--primary);
            background-color: var(--light-gray);
            border-left: 3px solid var(--primary);
        }

        .main-content {
            padding: 2rem;
        }

        .page-header {
            margin-bottom: 2rem;
        }

        .page-header h1 {
            font-size: 1.75rem;
            font-weight: 600;
            color: var(--dark);
            margin: 0;
        }

        .page-header p {
            color: #64748b;
            font-size: 0.95rem;
            margin: 0.5rem 0 0 0;
        }

        .stat-card {
            background: white;
            border-radius: 8px;
            padding: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }

        .stat-card:hover {
            transform: translateY(-2px);
        }

        .stat-number {
            font-size: 2.25rem;
            font-weight: 700;
            color: var(--primary);
            margin: 0;
        }

        .stat-label {
            color: #64748b;
            font-size: 0.875rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin: 0;
        }

        .stat-card.primary .stat-number {
            color: var(--primary);
        }

        .table-container {
            background: white;
            border-radius: 8px;
            padding: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }

        .btn-action {
            padding: 0.5rem 1rem;
            border-radius: 4px;
            font-size: 0.875rem;
            font-weight: 500;
            transition: all 0.2s;
            text-decoration: none;
            display: inline-block;
        }

        .btn-action-edit {
            color: var(--primary);
            background: rgba(79, 70, 229, 0.1);
            border: 1px solid var(--primary);
        }

        .btn-action-edit:hover {
            color: white;
            background: var(--primary);
        }

        .btn-action-delete {
            color: var(--danger);
            background: rgba(239, 68, 68, 0.1);
            border: 1px solid var(--danger);
        }

        .btn-action-delete:hover {
            color: white;
            background: var(--danger);
        }

        .btn-action-create {
            color: white;
            background: var(--primary);
            border: none;
        }

        .btn-action-create:hover {
            background: var(--primary-dark);
        }

        .form-label {
            font-weight: 500;
            color: var(--dark);
            margin-bottom: 0.5rem;
            display: block;
        }

        .form-control {
            border-radius: 4px;
            border: 1px solid #cbd5e1;
            padding: 0.75rem;
            font-size: 1rem;
            transition: border-color 0.2s;
        }

        .form-control:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
        }

        .form-select {
            border-radius: 4px;
            border: 1px solid #cbd5e1;
            padding: 0.75rem;
            font-size: 1rem;
            transition: border-color 0.2s;
        }

        .form-select:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
        }

        .alert-success {
            background-color: #d1e7dd;
            color: #0f5132;
            border: 1px solid #badbcc;
            padding: 0.75rem 1.25rem;
            border-radius: 4px;
            margin-bottom: 1rem;
        }

        .alert-error {
            background-color: #f8d7da;
            color: #842029;
            border: 1px solid #f5c2c7;
            padding: 0.75rem 1.25rem;
            border-radius: 4px;
            margin-bottom: 1rem;
        }

        @media (max-width: 768px) {
            .main-content {
                padding: 1rem;
            }
            
            .sidebar {
                padding: 1rem;
            }
        }
    </style>
</head>
<body>
    <div class="container-fluid">
        <div class="row">
            <!-- Sidebar -->
            <div class="col-md-2 sidebar bg-white">
                <div class="sidebar-brand">Student Management</div>
                <a href="?page=dashboard" class="sidebar-link <?= isset($_GET['page']) && $_GET['page'] === 'dashboard' ? 'active' : '' ?>">Dashboard</a>
                <a href="?page=add" class="sidebar-link <?= isset($_GET['page']) && $_GET['page'] === 'add' ? 'active' : '' ?>">Add Student</a>
            </div>
            
            <!-- Main Content -->
            <div class="col-md-10 main-content">
                <?php if ($success_message): ?>
                    <div class="alert-success">
                        <?php echo htmlspecialchars($success_message); ?>
                    </div>
                <?php endif; ?>

                <?php if ($error_message): ?>
                    <div class="alert-error">
                        <?php echo htmlspecialchars($error_message); ?>
                    </div>
                <?php endif; ?>

                <?php if (isset($_GET['page']) && $_GET['page'] === 'add'): ?>
                    <div class="page-header">
                        <h1>Add New Student</h1>
                    </div>
                    <form method="POST" action="">
                        <input type="hidden" name="action" value="save">
                        <div class="row mb-3">
                            <div class="col-md-6">
                                <label class="form-label" for="full_name">Full Name *</label>
                                <input type="text" class="form-control" id="full_name" name="full_name" required maxlength="100" placeholder="Enter full name">
                            </div>
                            <div class="col-md-6">
                                <label class="form-label" for="email">Email *</label>
                                <input type="email" class="form-control" id="email" name="email" required maxlength="100" placeholder="Enter email">
                            </div>
                        </div>
                        <div class="row mb-3">
                            <div class="col-md-4">
                                <label class="form-label" for="age">Age *</label>
                                <input type="number" class="form-control" id="age" name="age" required min="18" max="100" placeholder="Enter age">
                            </div>
                            <div class="col-md-8">
                                <label class="form-label" for="major">Major *</label>
                                <select class="form-select" id="major" name="major" required>
                                    <option value="" disabled selected>Select major</option>
                                    <option value="Computer Science">Computer Science</option>
                                    <option value="Electrical Engineering">Electrical Engineering</option>
                                    <option value="Mechanical Engineering">Mechanical Engineering</option>
                                    <option value="Business Administration">Business Administration</option>
                                    <option value="Mathematics">Mathematics</option>
                                    <option value="General Studies">General Studies</option>
                                </select>
                            </div>
                        </div>
                        <button type="submit" class="btn btn-action btn-action-create w-100 mb-3">Add Student</button>
                        <a href="?" class="text-muted small d-block mb-3">Back to Dashboard</a>
                    </form>
                <?php elseif (isset($_GET['page']) && $_GET['page'] === 'edit'): ?>
                    <?php
                        // Fetch student data for editing
                        $student_id = isset($_GET['id']) && is_numeric($_GET['id']) ? intval($_GET['id']) : 0;
                        $student = [];
                        
                        if ($student_id > 0) {
                            try {
                                $stmt = $pdo->prepare('SELECT id, full_name, email, age, major FROM students WHERE id = ?');
                                $stmt->execute([$student_id]);
                                $student = $stmt->fetch();
                            } catch (PDOException $e) {
                                $error_message = "Error fetching student: " . $e->getMessage();
                            }
                        }
                        
                        if (empty($student)) {
                            echo "<div class='alert-error'>Student not found.</div>";
                        }
                    ?>
                    <div class="page-header">
                        <h1>Edit Student</h1>
                    </div>
                    <?php if (!empty($error_message)): ?>
                        <div class="alert-error"><?= htmlspecialchars($error_message) ?></div>
                    <?php endif; ?>
                    <form method="POST" action="">
                        <input type="hidden" name="action" value="save">
                        <input type="hidden" name="student_id" value="<?= htmlspecialchars($student['id']) ?>">
                        <div class="row mb-3">
                            <div class="col-md-6">
                                <label class="form-label" for="edit_full_name">Full Name *</label>
                                <input type="text" class="form-control" id="edit_full_name" name="full_name" required maxlength="100" value="<?= htmlspecialchars($student['full_name']) ?>" placeholder="Enter full name">
                            </div>
                            <div class="col-md-6">
                                <label class="form-label" for="edit_email">Email *</label>
                                <input type="email" class="form-control" id="edit_email" name="email" required maxlength="100" value="<?= htmlspecialchars($student['email']) ?>" placeholder="Enter email">
                            </div>
                        </div>
                        <div class="row mb-3">
                            <div class="col-md-4">
                                <label class="form-label" for="edit_age">Age *</label>
                                <input type="number" class="form-control" id="edit_age" name="age" required min="18" max="100" value="<?= htmlspecialchars($student['age']) ?>" placeholder="Enter age">
                            </div>
                            <div class="col-md-8">
                                <label class="form-label" for="edit_major">Major *</label>
                                <select class="form-select" id="edit_major" name="major" required>
                                    <option value="" disabled selected><?= htmlspecialchars($student['major']) ?></option>
                                    <option value="Computer Science">Computer Science</option>
                                    <option value="Electrical Engineering">Electrical Engineering</option>
                                    <option value="Mechanical Engineering">Mechanical Engineering</option>
                                    <option value="Business Administration">Business Administration</option>
                                    <option value="Mathematics">Mathematics</option>
                                    <option value="General Studies">General Studies</option>
                                </select>
                            </div>
                        </div>
                        <button type="submit" class="btn btn-action btn-action-create w-100 mb-3">Update Student</button>
                        <a href="?" class="text-muted small d-block mb-3">Back to Dashboard</a>
                    </form>
                <?php else: ?>
                    <!-- Dashboard view -->
                    <div class="page-header">
                        <h1>Student Dashboard</h1>
                        <p>Manage your university student records</p>
                    </div>
                    
                    <!-- Statistics Row -->
                    <div class="row mb-4">
                        <div class="col-md-3 col-6 stat-card">
                            <div class="stat-number"><?= count($students) ?></div>
                            <div class="stat-label">Total Students</div>
                        </div>
                    </div>
                    
                    <!-- Students Table -->
                    <div class="table-container">
                        <h2 class="mb-3">Registered Students</h2>
                        
                        <?php if (empty($students)): ?>
                            <div class="text-muted small">
                                No students found. Add your first student using the form above.
                            </div>
                        <?php else: ?>
                            <table class="table table-hover table-light">
                                <thead>
                                    <tr>
                                        <th>ID</th>
                                        <th>Full Name</th>
                                        <th>Email</th>
                                        <th>Age</th>
                                        <th>Major</th>
                                        <th>Registered</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <?php foreach ($students as $student): ?>
                                        <tr>
                                            <td><?= htmlspecialchars($student['id']) ?></td>
                                            <td><?= htmlspecialchars($student['full_name']) ?></td>
                                            <td><?= htmlspecialchars($student['email']) ?></td>
                                            <td><?= htmlspecialchars($student['age']) ?></td>
                                            <td><?= htmlspecialchars($student['major']) ?></td>
                                            <td><?= htmlspecialchars($student['created_at']) ?></td>
                                            <td>
                                                <a href="?page=edit&id=<?= $student['id'] ?>" class="btn-action btn-action-edit me-1">Edit</a>
                                                <form method="POST" style="display:inline;" onreturn="return confirm('Are you sure you want to delete this student?');">
                                                    <input type="hidden" name="action" value="delete">
                                                    <input type="hidden" name="student_id" value="<?= $student['id'] ?>">
                                                    <button type="submit" class="btn-action btn-action-delete" onclick="return confirm('Are you sure you want to delete student #<?= $student['id'] ?>?')">Delete</button>
                                                </form>
                                            </td>
                                        </tr>
                                    <?php endforeach; ?>
                                </tbody>
                            </table>
                        <?php endif; ?>
                    </div>
                    
                    <!-- Add Student Button -->
                    <div class="d-grid mb-3">
                        <a href="?page=add" class="btn-action btn-action-create">Add New Student</a>
                    </div>
                <?php endif; ?>
            </div>
        </div>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/bootstrap/5.3.0/js/bootstrap.bundle.min.js"></script>
</body>
</html>