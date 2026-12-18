<?php
declare(strict_types=1);

session_start(['cookie_httponly' => true, 'cookie_samesite' => 'Lax']);
$_SESSION['token'] ??= bin2hex(random_bytes(32));
const PROGRAMS = ['Business', 'Computer Science', 'Data Science', 'Design'];

function h(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function initials(string $name): string
{
    preg_match_all('/(?:^|\s)(\S)/u', $name, $matches);
    return strtoupper(implode('', array_slice($matches[1], 0, 2)));
}

function fail(int $status, string $message): never
{
    http_response_code($status);
    header('Content-Type: text/plain; charset=utf-8');
    exit($message);
}

function field(string $name): string
{
    return is_string($_POST[$name] ?? null) ? trim($_POST[$name]) : '';
}

$mode = $_GET['action'] ?? 'list';
$id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT);
$titles = ['list' => 'Student directory', 'new' => 'Add student', 'edit' => 'Edit student', 'delete' => 'Delete student'];
if (!is_string($mode) || !isset($titles[$mode])) {
    fail(404, 'Page not found.');
}
$post = $_SERVER['REQUEST_METHOD'] === 'POST';
if ($post && ($mode === 'list' || !hash_equals($_SESSION['token'], field('token')))) {
    fail(403, 'This form has expired. Return to the directory and try again.');
}

$errors = [];
$record = ['student_code' => '', 'full_name' => '', 'email' => '', 'program' => '', 'study_year' => '1'];
try {
    $db = new PDO(
        'mysql:host=' . getenv('DB_HOST') . ';dbname=' . getenv('DB_NAME') . ';charset=utf8mb4',
        getenv('DB_USER'), getenv('DB_PASSWORD'),
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_EMULATE_PREPARES => false,
         PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]
    );

    if ($mode === 'list') {
        $students = $db->query('SELECT * FROM students ORDER BY full_name, id')->fetchAll();
    } elseif ($mode !== 'new') {
        $stmt = $db->prepare('SELECT * FROM students WHERE id = ?');
        $stmt->execute([$id]);
        $record = $stmt->fetch();
        if (!$record) {
            fail(404, 'Student not found. Return to the directory and try again.');
        }
    }

    if ($post && $mode !== 'delete') {
        $record = [
            'student_code' => strtoupper(field('student_code')),
            'full_name' => field('full_name'),
            'email' => field('email'),
            'program' => field('program'),
            'study_year' => field('study_year'),
        ];
        if (!preg_match('/^[A-Z0-9][A-Z0-9-]{1,15}$/D', $record['student_code'])) {
            $errors[] = 'Use 2 to 16 letters, digits or hyphens for the ID. Start with a letter or digit.';
        }
        if (!preg_match('/^.{1,100}$/uD', $record['full_name'])) {
            $errors[] = 'Enter a name of up to 100 characters.';
        }
        if (strlen($record['email']) > 254 || !filter_var($record['email'], FILTER_VALIDATE_EMAIL)) {
            $errors[] = 'Enter a valid email address.';
        }
        if (!in_array($record['program'], PROGRAMS, true) || !in_array($record['study_year'], ['1','2','3','4'], true)) {
            $errors[] = 'Choose a program and study year from the available options.';
        }
    }

    if ($post && !$errors) {
        try {
            if ($mode === 'new') {
                $db->prepare('INSERT INTO students (student_code, full_name, email, program, study_year)
                              VALUES (:student_code, :full_name, :email, :program, :study_year)')->execute($record);
            } elseif ($mode === 'edit') {
                $db->prepare('UPDATE students SET student_code=:student_code, full_name=:full_name,
                              email=:email, program=:program, study_year=:study_year WHERE id=:id')
                   ->execute($record + ['id' => $id]);
            } else {
                $db->prepare('DELETE FROM students WHERE id=?')->execute([$id]);
            }
            $_SESSION['notice'] = $record['full_name'] . match ($mode) {
                'new' => ' was added.', 'edit' => ' was updated.', 'delete' => ' was removed.'
            };
            header('Location: /', true, 303);
            exit;
        } catch (PDOException $e) {
            if (($e->errorInfo[1] ?? null) !== 1062) {
                throw $e;
            }
            $errors[] = 'That student ID or email is already registered. Use a different one.';
        }
    }
} catch (PDOException $e) {
    error_log('Rollbook database error ' . $e->getCode());
    fail(503, 'The student database is unavailable. Check the db container and retry.');
}

$notice = $_SESSION['notice'] ?? '';
unset($_SESSION['notice']);
if ($errors) {
    http_response_code(422);
}
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title><?= h($titles[$mode]) ?> · Rollbook</title>
  <link rel="stylesheet" href="/style.css">
  <script src="/directory.js" defer></script>
</head>
<body>
  <svg class="icons" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <symbol id="book" viewBox="0 0 24 24"><path d="M3 5Q7 3 12 6Q17 3 21 5V19Q17 17 12 20Q7 17 3 19ZM12 6V20"/></symbol>
    <symbol id="plus" viewBox="0 0 24 24"><path d="M5 12H19M12 5V19"/></symbol>
    <symbol id="search" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/></symbol>
    <symbol id="edit" viewBox="0 0 24 24"><path d="m4 15-1 6 6-1L21 8 16 3Zm9-9 5 5"/></symbol>
    <symbol id="trash" viewBox="0 0 24 24"><path d="M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7M14 10v7"/></symbol>
    <symbol id="back" viewBox="0 0 24 24"><path d="M21 12H3m7-7-7 7 7 7"/></symbol>
  </svg>
  <header><div class="wrap bar">
    <a class="brand" href="/"><span class="logo"><svg aria-hidden="true"><use href="#book"/></svg></span> Rollbook</a>
    <span class="online">MySQL connected</span>
  </div></header>

  <?php if ($mode === 'list'): ?>
  <main class="wrap">
    <div class="heading">
      <div>
        <h1>Student directory</h1>
        <p>Manage student profiles, programs and study years.</p>
      </div>
      <a class="button primary" href="/?action=new"><svg aria-hidden="true"><use href="#plus"/></svg>Add student</a>
    </div>
    <?php if ($notice): ?><p class="notice" role="status"><?= h($notice) ?></p><?php endif ?>
    <section class="panel" aria-label="Registered students">
      <div class="tools">
        <h2>All students <span class="total"><?= count($students) ?></span></h2>
        <div class="filters" hidden>
          <div class="search"><svg aria-hidden="true"><use href="#search"/></svg>
            <input aria-label="Search by name, ID or email" type="search" id="query" placeholder="Search name, ID or email">
          </div>
          <select aria-label="Filter by program" id="filter">
            <option value="">All programs</option>
            <?php foreach (PROGRAMS as $p): ?><option><?= h($p) ?></option><?php endforeach ?>
          </select>
        </div>
      </div>
      <table>
        <thead><tr><th>Student</th><th>Student ID</th><th>Program</th><th>Study year</th><th>Actions</th></tr></thead>
        <tbody>
          <?php foreach ($students as $s): ?>
          <tr data-program="<?= h($s['program']) ?>">
            <td><div class="profile">
              <span aria-hidden="true" class="avatar tone<?= ($s['id'] - 1) % 6 ?>"><?= h(initials($s['full_name'])) ?></span>
              <div><strong><?= h($s['full_name']) ?></strong><small><?= h($s['email']) ?></small></div>
            </div></td>
            <td data-label="Student ID"><span class="code"><?= h($s['student_code']) ?></span></td>
            <td data-label="Program"><?= h($s['program']) ?></td>
            <td data-label="Study year"><span class="year">Year <?= h($s['study_year']) ?></span></td>
            <td><div class="actions">
              <a href="/?action=edit&amp;id=<?= $s['id'] ?>" title="Edit student" aria-label="Edit <?= h($s['full_name']) ?>"><svg aria-hidden="true"><use href="#edit"/></svg></a>
              <a class="delete" href="/?action=delete&amp;id=<?= $s['id'] ?>" title="Delete student" aria-label="Delete <?= h($s['full_name']) ?>"><svg aria-hidden="true"><use href="#trash"/></svg></a>
            </div></td>
          </tr>
          <?php endforeach ?>
        </tbody>
      </table>
      <div class="results">
        <span id="count" role="status"><?= $students ? 'Showing ' . count($students) . ' of ' . count($students) : 'No students registered yet.' ?></span>
        <button type="button" id="reset" hidden>Clear filters</button>
      </div>
    </section>
  </main>

  <?php else: ?>
  <main class="wrap compact">
    <a class="back" href="/"><svg aria-hidden="true"><use href="#back"/></svg>Student directory</a>
    <form class="panel" method="post">
      <input type="hidden" name="token" value="<?= h($_SESSION['token']) ?>">
      <h1><?= h($titles[$mode]) ?></h1>
      <?php if ($errors): ?>
        <div class="error" role="alert">
          <?php foreach ($errors as $error): ?><div><?= h($error) ?></div><?php endforeach ?>
        </div>
      <?php endif ?>
      <?php if ($mode === 'delete'): ?>
        <p>Remove <strong><?= h($record['full_name']) ?> (<?= h($record['student_code']) ?>)</strong> from the directory? This permanently deletes the record.</p>
      <?php else: ?>
        <p>All fields are required. Each student needs a unique ID and email.</p>
        <div class="grid">
          <label>Full name<input name="full_name" required maxlength="100" value="<?= h($record['full_name']) ?>"></label>
          <label>Student ID<input name="student_code" required minlength="2" maxlength="16" placeholder="ST-1007" value="<?= h($record['student_code']) ?>"></label>
          <label class="wide">Email address<input name="email" required type="email" maxlength="254" value="<?= h($record['email']) ?>"></label>
          <label>Program<select name="program" required>
            <option value="">Choose a program</option>
            <?php foreach (PROGRAMS as $p): ?><option <?= $p === $record['program'] ? 'selected' : '' ?>><?= h($p) ?></option><?php endforeach ?>
          </select></label>
          <label>Study year<select name="study_year" required>
            <?php foreach (range(1, 4) as $year): ?>
              <option value="<?= $year ?>" <?= $year === (int) $record['study_year'] ? 'selected' : '' ?>>Year <?= $year ?></option>
            <?php endforeach ?>
          </select></label>
        </div>
      <?php endif ?>
      <div class="buttons">
        <a class="button" href="/">Cancel</a>
        <button class="button <?= $mode === 'delete' ? 'danger' : 'primary' ?>" type="submit"><?= $mode === 'edit' ? 'Save changes' : h($titles[$mode]) ?></button>
      </div>
    </form>
  </main>
  <?php endif ?>
</body>
</html>
