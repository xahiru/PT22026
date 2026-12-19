<?php
// One page for both adding (no id) and editing (with id)
require 'db.php';
$pdo = db();
$id = (int) ($_GET['id'] ?? 0);
$fields = ['student_no' => 'Student ID', 'full_name' => 'Full name', 'email' => 'Email', 'major' => 'Major'];
$limits = ['student_no' => 20, 'full_name' => 100, 'email' => 120, 'major' => 100];
$student = array_fill_keys(array_keys($fields), '');
$error = '';

if ($id) {
    $query = $pdo->prepare('SELECT * FROM students WHERE id = ?');
    $query->execute([$id]);
    $student = $query->fetch();
    if (!$student) {
        http_response_code(404);
        exit('Student not found.');
    }
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    foreach ($fields as $name => $label) {
        $student[$name] = trim($_POST[$name] ?? '');
        if ($student[$name] === '') {
            $error = "$label is required.";
        } elseif (mb_strlen($student[$name]) > $limits[$name]) {
            $error = "$label is too long.";
        }
    }
    if (!$error && !filter_var($student['email'], FILTER_VALIDATE_EMAIL)) {
        $error = 'Please enter a valid email address.';
    }

    if (!$error) {
        $values = [$student['student_no'], $student['full_name'], $student['email'], $student['major']];
        try {
            if ($id) {
                $sql = 'UPDATE students SET student_no = ?, full_name = ?, email = ?, major = ? WHERE id = ?';
                $pdo->prepare($sql)->execute([...$values, $id]);
            } else {
                $sql = 'INSERT INTO students (student_no, full_name, email, major) VALUES (?, ?, ?, ?)';
                $pdo->prepare($sql)->execute($values);
            }
            header('Location: index.php?msg=' . ($id ? 'updated' : 'added'));
            exit;
        } catch (PDOException $ex) {
            if ($ex->errorInfo[1] !== 1062) {   // 1062 = duplicate value
                throw $ex;
            }
            $error = 'This student ID is already registered.';
        }
    }
}
require 'header.php';
?>
<h1><?= $id ? 'Edit student' : 'Add student' ?></h1>
<?php if ($error): ?><p class="notice error"><?= e($error) ?></p><?php endif; ?>
<form method="post" class="student-form">
  <?php foreach ($fields as $name => $label): ?>
    <label><?= $label ?>
      <input name="<?= $name ?>" type="<?= $name === 'email' ? 'email' : 'text' ?>"
             maxlength="<?= $limits[$name] ?>" value="<?= e($student[$name]) ?>" required>
    </label>
  <?php endforeach; ?>
  <button class="button" type="submit">Save</button>
  <a href="index.php">Cancel</a>
</form>
</main>
</body>
</html>
