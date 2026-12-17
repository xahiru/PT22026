<?php
require 'db.php';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';

    if ($action === 'add') {
        $pdo->beginTransaction();

        try {
            $sequence = $pdo->prepare(
                "SELECT next_id FROM student_id_sequence
                 WHERE sequence_name = 'students' FOR UPDATE"
            );
            $sequence->execute();
            $studentId = (string) $sequence->fetchColumn();

            $advance = $pdo->prepare(
                "UPDATE student_id_sequence SET next_id = next_id + 1
                 WHERE sequence_name = 'students'"
            );
            $advance->execute();

            $query = $pdo->prepare(
                "INSERT INTO students (id, name, email, department) VALUES (?, ?, ?, ?)"
            );
            $query->execute([
                $studentId,
                trim($_POST['name']),
                trim($_POST['email']),
                trim($_POST['department'])
            ]);

            $pdo->commit();
        } catch (Throwable $error) {
            $pdo->rollBack();
            throw $error;
        }
    }

    if ($action === 'update') {
        $query = $pdo->prepare(
            "UPDATE students SET name = ?, email = ?, department = ? WHERE id = ?"
        );
        $query->execute([
            trim($_POST['name']),
            trim($_POST['email']),
            trim($_POST['department']),
            (int) $_POST['id']
        ]);
    }

    if ($action === 'delete') {
        $query = $pdo->prepare("DELETE FROM students WHERE id = ?");
        $query->execute([(int) $_POST['id']]);
    }

    header('Location: index.php');
    exit;
}

$search = trim($_GET['search'] ?? '');

if ($search !== '') {
    $query = $pdo->prepare(
        "SELECT * FROM students
         WHERE id LIKE ? OR name LIKE ? OR email LIKE ? OR department LIKE ?
         ORDER BY id DESC"
    );
    $term = "%$search%";
    $query->execute([$term, $term, $term, $term]);
    $students = $query->fetchAll(PDO::FETCH_ASSOC);
} else {
    $students = $pdo
        ->query("SELECT * FROM students ORDER BY id DESC")
        ->fetchAll(PDO::FETCH_ASSOC);
}

function e(string $value): string
{
    return htmlspecialchars($value, ENT_QUOTES, 'UTF-8');
}
?>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Management System</title>
    <style>
        :root { --navy:#172554; --blue:#2563eb; --sky:#eff6ff; --purple:#7c3aed; --text:#1e293b; --muted:#64748b; --white:#fff; --border:#dbeafe; }
        * { box-sizing:border-box; }
        body { margin:0; min-height:100vh; font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif; color:var(--text); background:linear-gradient(135deg,#dbeafe 0%,#ede9fe 48%,#f8fafc 100%); }
        .page { width:min(1450px,96%); margin:0 auto; padding:48px 0 64px; }
        header { text-align:center; margin-bottom:34px; }
        h1 { margin:0; color:var(--navy); font-size:clamp(2rem,4vw,3.2rem); letter-spacing:-.04em; }
        header p { margin:10px 0 0; color:var(--muted); font-size:1.05rem; }
        .layout { display:grid; grid-template-columns:minmax(280px,.65fr) minmax(820px,2.35fr); gap:24px; align-items:start; }
        .layout > .card:last-child { min-width:0; }
        .card { background:rgba(255,255,255,.94); border:1px solid rgba(255,255,255,.8); border-radius:22px; padding:26px; box-shadow:0 20px 45px rgba(30,41,59,.12); }
        h2 { margin:0 0 8px; color:var(--navy); font-size:1.35rem; }
        .hint { margin:0 0 22px; color:var(--muted); font-size:.92rem; }
        label { display:block; margin:16px 0 7px; font-weight:700; font-size:.88rem; }
        input { width:100%; border:1px solid var(--border); border-radius:11px; padding:12px 13px; font:inherit; color:var(--text); background:#f8fbff; outline:none; }
        input:focus { border-color:var(--blue); box-shadow:0 0 0 3px rgba(37,99,235,.14); }
        button { border:0; border-radius:11px; padding:11px 15px; font:inherit; font-weight:700; cursor:pointer; transition:transform .15s,opacity .15s; }
        button:hover { transform:translateY(-1px); opacity:.92; }
        .primary { width:100%; margin-top:22px; color:var(--white); background:linear-gradient(135deg,var(--blue),var(--purple)); }
        .toolbar { display:flex; gap:10px; margin:18px 0 20px; }
        .toolbar input { flex:1; }
        .search { color:var(--white); background:var(--navy); }
        .clear { color:var(--navy); background:#e0e7ff; text-decoration:none; display:inline-flex; align-items:center; padding:0 14px; border-radius:11px; }
        .table-wrap { overflow-x:auto; }
        table { width:100%; border-collapse:collapse; table-layout:fixed; min-width:900px; }
        th { padding:13px 10px; text-align:left; color:#475569; background:var(--sky); font-size:.82rem; text-transform:uppercase; letter-spacing:.04em; white-space:nowrap; }
        th:nth-child(1) { width:11%; } th:nth-child(2) { width:22%; } th:nth-child(3) { width:27%; } th:nth-child(4) { width:22%; } th:nth-child(5) { width:18%; }
        td { padding:12px 10px; border-bottom:1px solid #e2e8f0; vertical-align:middle; }
        td[colspan="3"] { padding:0 10px; }
        td[colspan="3"] > form { display:grid; grid-template-columns:1fr 1.23fr 1fr; gap:0; align-items:center; }
        td input { min-width:0; padding:9px 6px; background:transparent; border:0; border-radius:0; color:#000; box-shadow:none; }
        td input:focus { border:0; box-shadow:none; background:#f8fafc; }
        td input[name="name"], #name { text-transform:uppercase; }
        .id { color:#000; font-weight:400; }
        .actions { display:flex; gap:7px; }
        .update { color:#1d4ed8; background:#dbeafe; }
        .delete { color:#991b1b; background:#fee2e2; }
        .empty { padding:26px 10px; text-align:center; color:var(--muted); }
        @media (max-width:800px) { .page { padding-top:30px; } .layout { grid-template-columns:1fr; } .card { padding:21px; } }
    </style>
</head>
<body>
    <main class="page">
        <header>
            <h1>Student Management System</h1>
            <p>Manage student records simply and efficiently.</p>
        </header>

        <section class="layout">
            <div class="card">
                <h2>Add Student</h2>
                <p class="hint">Add a new student to the database.</p>
                <form method="post">
                    <input type="hidden" name="action" value="add">
                    <label for="name">Full name</label>
                    <input id="name" type="text" name="name" placeholder="e.g. Alex Johnson" required>
                    <label for="email">Email address</label>
                    <input id="email" type="email" name="email" placeholder="alex@example.com" required>
                    <label for="department">Department</label>
                    <input id="department" type="text" name="department" placeholder="e.g. Computer Science" required>
                    <button class="primary" type="submit">Add Student</button>
                </form>
            </div>

            <div class="card">
                <h2>Registered Students</h2>
                <p class="hint">Search, update, or remove student records.</p>
                <form class="toolbar" method="get">
                    <input type="search" name="search" value="<?= e($search) ?>" placeholder="Search by ID, name, email, or department">
                    <button class="search" type="submit">Search</button>
                    <?php if ($search !== ''): ?><a class="clear" href="index.php">Clear</a><?php endif; ?>
                </form>

                <div class="table-wrap">
                    <?php if (!$students): ?>
                        <div class="empty">No students found.</div>
                    <?php else: ?>
                        <table>
                            <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Department</th><th>Actions</th></tr></thead>
                            <tbody>
                                <?php foreach ($students as $student): ?>
                                    <tr>
                                        <?php $updateForm = 'update-' . e((string)$student['id']); ?>
                                        <td class="id">
                                            <?= e((string)$student['id']) ?>
                                            <form id="<?= $updateForm ?>" method="post"></form>
                                            <input form="<?= $updateForm ?>" type="hidden" name="id" value="<?= e((string)$student['id']) ?>">
                                            <input form="<?= $updateForm ?>" type="hidden" name="action" value="update">
                                        </td>
                                        <td><input form="<?= $updateForm ?>" type="text" name="name" value="<?= e($student['name']) ?>" required></td>
                                        <td><input form="<?= $updateForm ?>" type="email" name="email" value="<?= e($student['email']) ?>" required></td>
                                        <td><input form="<?= $updateForm ?>" type="text" name="department" value="<?= e($student['department']) ?>" required></td>
                                        <td class="actions">
                                                <button class="update" type="submit" form="<?= $updateForm ?>">Update</button>
                                            <form method="post">
                                                <input type="hidden" name="id" value="<?= e((string)$student['id']) ?>">
                                                <input type="hidden" name="action" value="delete">
                                                <button class="delete" type="submit">Delete</button>
                                            </form>
                                        </td>
                                    </tr>
                                <?php endforeach; ?>
                            </tbody>
                        </table>
                    <?php endif; ?>
                </div>
            </div>
        </section>
    </main>
</body>
</html>
