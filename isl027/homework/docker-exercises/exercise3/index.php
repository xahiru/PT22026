<?php
session_start();
$pdo = new PDO('mysql:host=db;dbname='.getenv('DB_NAME').';charset=utf8mb4', getenv('DB_USER'), getenv('DB_PASSWORD'), [PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC]);
function h($v) { return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }
$_SESSION['csrf'] ??= bin2hex(random_bytes(32));
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!hash_equals($_SESSION['csrf'], (string)($_POST['csrf'] ?? ''))) { http_response_code(400); exit('Invalid request'); }
    $action = $_POST['action'] ?? '';
    $id = filter_var($_POST['id'] ?? '', FILTER_VALIDATE_INT);
    try {
        if ($action === 'delete' && $id > 0) {
            $pdo->prepare('DELETE FROM students WHERE id=?')->execute([$id]);
            $_SESSION['message'] = 'Student deleted.';
        } elseif ($action === 'add' || ($action === 'update' && $id > 0)) {
            $number = trim($_POST['student_number'] ?? '');
            $name = trim($_POST['name'] ?? '');
            $email = trim($_POST['email'] ?? '');
            $major = trim($_POST['major'] ?? '');
            if (!$number || !$name || !$major || !filter_var($email,FILTER_VALIDATE_EMAIL) || strlen($number)>30 || strlen($name)>100 || strlen($email)>150 || strlen($major)>100) { throw new InvalidArgumentException('Please enter valid student details.'); }
            if ($action === 'add') {
                $pdo->prepare('INSERT INTO students(student_number,name,email,major) VALUES (?,?,?,?)')->execute([$number,$name,$email,$major]);
            } else {
                $pdo->prepare('UPDATE students SET student_number=?,name=?,email=?,major=? WHERE id=?')->execute([$number,$name,$email,$major,$id]);
            }
            $_SESSION['message'] = $action === 'add' ? 'Student added.' : 'Student updated.';
        } else { throw new InvalidArgumentException('Invalid action.'); }
    } catch (InvalidArgumentException $e) { $_SESSION['message'] = $e->getMessage(); }
      catch (PDOException $e) { if ($e->getCode() !== '23000') { throw $e; } $_SESSION['message'] = 'Student number or email already exists.'; }
    header('Location: /', true, 303); exit;
}
$edit = null;
if (isset($_GET['edit'])) {
    $stmt = $pdo->prepare('SELECT * FROM students WHERE id=?');
    $stmt->execute([(int)$_GET['edit']]);
    $edit = $stmt->fetch() ?: null;
}
$students = $pdo->query('SELECT * FROM students ORDER BY id DESC')->fetchAll();
$message = $_SESSION['message'] ?? ''; unset($_SESSION['message']);
?>
<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>StudentDesk</title><link rel="stylesheet" href="style.css"></head>
<body><header><strong>StudentDesk.</strong><span>PHP / MySQL / Docker</span></header><main>
<p class="tag">ACADEMIC ADMINISTRATION</p><h1>Student Management</h1><p>Manage student records from a single workspace.</p>
<div class="stat">Total students <strong><?= count($students) ?></strong> Database connected</div>
<?php if ($message): ?><p class="notice" role="status"><?= h($message) ?></p><?php endif; ?>
<section><h2><?= $edit ? 'Edit student' : 'Add new student' ?></h2>
<form method="post" class="fields">
<input type="hidden" name="csrf" value="<?= h($_SESSION['csrf']) ?>">
<input type="hidden" name="action" value="<?= $edit ? 'update' : 'add' ?>">
<input type="hidden" name="id" value="<?= h($edit['id'] ?? '') ?>">
<label>Student number<input name="student_number" maxlength="30" required value="<?= h($edit['student_number'] ?? '') ?>"></label>
<label>Full name<input name="name" maxlength="100" required value="<?= h($edit['name'] ?? '') ?>"></label>
<label>Email<input name="email" type="email" maxlength="150" required value="<?= h($edit['email'] ?? '') ?>"></label>
<label>Major<input name="major" maxlength="100" required value="<?= h($edit['major'] ?? '') ?>"></label>
<div><button><?= $edit ? 'Save changes' : 'Add student' ?></button> <?php if ($edit): ?><a href="/">Cancel</a><?php endif; ?></div>
</form></section>
<section><h2>Student directory</h2><div class="table-wrap"><table><thead><tr><th>Number</th><th>Name</th><th>Email</th><th>Major</th><th>Actions</th></tr></thead><tbody>
<?php foreach ($students as $s): ?><tr><td><?= h($s['student_number']) ?></td><td><?= h($s['name']) ?></td><td><?= h($s['email']) ?></td><td><?= h($s['major']) ?></td><td class="actions"><a href="/?edit=<?= (int)$s['id'] ?>">Edit</a><form method="post" onsubmit="return confirm('Delete this student?')"><input type="hidden" name="csrf" value="<?= h($_SESSION['csrf']) ?>"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="<?= (int)$s['id'] ?>"><button class="delete">Delete</button></form></td></tr><?php endforeach; ?>
</tbody></table></div></section></main><footer>StudentDesk | Docker Exercise 3</footer></body></html>