<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';

$pdo = db();
$studentCount = (int) $pdo->query('SELECT COUNT(*) FROM students')->fetchColumn();

$id = null;
if (isset($_GET['id'])) {
    $candidate = filter_var($_GET['id'], FILTER_VALIDATE_INT);
    if ($candidate !== false && $candidate > 0) {
        $id = (int) $candidate;
    }
}

$form = [
    'student_number' => '',
    'full_name' => '',
    'email' => '',
    'phone' => '',
    'program' => '',
    'year_of_study' => '1',
    'gpa' => '',
];
$errors = [];
$formError = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!csrf_is_valid($_POST['csrf'] ?? null)) {
        set_flash('error', 'Your session token expired. Please try again.');
        header('Location: form.php' . ($id ? '?id=' . $id : ''));
        exit;
    }

    $postedId = filter_var($_POST['id'] ?? null, FILTER_VALIDATE_INT);
    $id = ($postedId !== false && $postedId > 0) ? (int) $postedId : null;

    foreach (array_keys($form) as $field) {
        $form[$field] = trim((string) ($_POST[$field] ?? ''));
    }
    $form['email'] = strtolower($form['email']);

    if ($form['student_number'] === '') {
        $errors['student_number'] = 'A student number is required.';
    } elseif (!preg_match('/^[A-Za-z0-9-]{4,20}$/', $form['student_number'])) {
        $errors['student_number'] = 'Use 4&ndash;20 letters, numbers, or hyphens.';
    }

    if ($form['full_name'] === '') {
        $errors['full_name'] = 'A full name is required.';
    } elseif (mb_strlen($form['full_name']) < 2 || mb_strlen($form['full_name']) > 120) {
        $errors['full_name'] = 'The name must be between 2 and 120 characters.';
    }

    if ($form['email'] === '') {
        $errors['email'] = 'An email address is required.';
    } elseif (!filter_var($form['email'], FILTER_VALIDATE_EMAIL)) {
        $errors['email'] = 'Enter a valid email address.';
    }

    if ($form['phone'] !== '' && !preg_match('/^[0-9+()\-\s.]{7,30}$/', $form['phone'])) {
        $errors['phone'] = 'Enter a valid phone number (7&ndash;30 digits or symbols).';
    }

    if ($form['program'] === '') {
        $errors['program'] = 'A program is required.';
    } elseif (mb_strlen($form['program']) > 100) {
        $errors['program'] = 'The program name must be 100 characters or fewer.';
    }

    if (!in_array($form['year_of_study'], ['1', '2', '3', '4'], true)) {
        $errors['year_of_study'] = 'Choose a year between 1 and 4.';
    }

    if ($form['gpa'] === '') {
        $errors['gpa'] = 'A GPA is required.';
    } elseif (!is_numeric($form['gpa']) || (float) $form['gpa'] < 0 || (float) $form['gpa'] > 4) {
        $errors['gpa'] = 'GPA must be a number between 0.00 and 4.00.';
    }

    // Check the two unique columns before writing, so the user gets a useful
    // field-level error instead of a raw database exception.
    if ($form['student_number'] !== '') {
        $duplicate = $pdo->prepare(
            'SELECT id FROM students WHERE student_number = ? AND id <> ? LIMIT 1'
        );
        $duplicate->execute([$form['student_number'], $id ?? 0]);
        if ($duplicate->fetchColumn() !== false) {
            $errors['student_number'] = 'That student number is already registered.';
        }
    }

    if ($form['email'] !== '') {
        $duplicate = $pdo->prepare(
            'SELECT id FROM students WHERE email = ? AND id <> ? LIMIT 1'
        );
        $duplicate->execute([$form['email'], $id ?? 0]);
        if ($duplicate->fetchColumn() !== false) {
            $errors['email'] = 'That email address is already registered.';
        }
    }

    if ($_SERVER['REQUEST_METHOD'] === 'POST' && $id !== null && !$errors) {
        $exists = $pdo->prepare('SELECT full_name FROM students WHERE id = ?');
        $exists->execute([$id]);
        if ($exists->fetchColumn() === false) {
            set_flash('error', 'That student record no longer exists.');
            header('Location: index.php');
            exit;
        }
    }

    if (!$errors) {
        $values = [
            ':student_number' => $form['student_number'],
            ':full_name' => $form['full_name'],
            ':email' => $form['email'],
            ':phone' => $form['phone'],
            ':program' => $form['program'],
            ':year_of_study' => (int) $form['year_of_study'],
            ':gpa' => number_format((float) $form['gpa'], 2, '.', ''),
        ];

        try {
            if ($id !== null) {
                $query = $pdo->prepare(
                    'UPDATE students
                     SET student_number = :student_number,
                         full_name = :full_name,
                         email = :email,
                         phone = :phone,
                         program = :program,
                         year_of_study = :year_of_study,
                         gpa = :gpa
                     WHERE id = :id'
                );
                $values[':id'] = $id;
                $query->execute($values);
                set_flash('success', $form['full_name'] . ' was updated successfully.');
            } else {
                $query = $pdo->prepare(
                    'INSERT INTO students (student_number, full_name, email, phone, program, year_of_study, gpa)
                     VALUES (:student_number, :full_name, :email, :phone, :program, :year_of_study, :gpa)'
                );
                $query->execute($values);
                set_flash('success', $form['full_name'] . ' was added to the student directory.');
            }

            header('Location: index.php');
            exit;
        } catch (PDOException $exception) {
            if ($exception->getCode() === '23000') {
                $formError = 'A unique field (student number or email) is already in use.';
            } else {
                $formError = 'The record could not be saved. Please check the database and try again.';
            }
        }
    } else {
        $formError = 'Please correct the highlighted fields and try again.';
    }
} elseif ($id !== null) {
    $statement = $pdo->prepare('SELECT * FROM students WHERE id = ?');
    $statement->execute([$id]);
    $existing = $statement->fetch();

    if (!$existing) {
        set_flash('error', 'The student record you requested could not be found.');
        header('Location: index.php');
        exit;
    }

    $form = [
        'student_number' => (string) $existing['student_number'],
        'full_name' => (string) $existing['full_name'],
        'email' => (string) $existing['email'],
        'phone' => (string) $existing['phone'],
        'program' => (string) $existing['program'],
        'year_of_study' => (string) $existing['year_of_study'],
        'gpa' => format_gpa($existing['gpa']),
    ];
}

$isEdit = $id !== null;
$pageTitle = $isEdit ? 'Edit student' : 'Add student';
$eyebrow = $isEdit ? 'Update an existing record' : 'New directory entry';
$activeNav = $isEdit ? 'students' : 'add';

require __DIR__ . '/partials/header.php';
?>

<div class="form-page">
  <div class="form-card">
    <div class="form-card-head">
      <div>
        <a class="back-link" href="index.php"><span aria-hidden="true">&larr;</span> Back to students</a>
        <h2><?= $isEdit ? 'Edit student details' : 'Create a student record' ?></h2>
        <p>
          <?= $isEdit
              ? 'Update the information below and save your changes.'
              : 'Add the student&rsquo;s identity, contact details, and academic information.' ?>
        </p>
      </div>
      <span class="form-card-icon" aria-hidden="true"><?= icon($isEdit ? 'edit' : 'add', 24) ?></span>
    </div>

    <?php if ($formError !== ''): ?>
      <div class="form-alert" role="alert">
        <span class="form-alert-icon"><?= icon('alert', 18) ?></span>
        <span><?= e($formError) ?></span>
      </div>
    <?php endif; ?>

    <form method="post" action="form.php<?= $isEdit ? '?id=' . $id : '' ?>" novalidate>
      <input type="hidden" name="csrf" value="<?= e(csrf_token()) ?>">
      <?php if ($isEdit): ?>
        <input type="hidden" name="id" value="<?= (int) $id ?>">
      <?php endif; ?>

      <fieldset class="form-section">
        <legend>
          <span class="legend-number">01</span>
          <span>
            <strong>Student identity</strong>
            <small>Who is this record for?</small>
          </span>
        </legend>

        <div class="form-grid">
          <div class="field">
            <label for="student_number">Student number <span>*</span></label>
            <input
              type="text"
              id="student_number"
              name="student_number"
              value="<?= e($form['student_number']) ?>"
              placeholder="e.g. 20243120101"
              maxlength="20"
              autocomplete="off"
              required
              aria-invalid="<?= isset($errors['student_number']) ? 'true' : 'false' ?>"
              <?= isset($errors['student_number']) ? 'aria-describedby="student_number_error"' : '' ?>
            >
            <?php if (isset($errors['student_number'])): ?>
              <small class="field-error" id="student_number_error"><?= $errors['student_number'] ?></small>
            <?php else: ?>
              <small class="field-hint">4&ndash;20 letters, numbers, or hyphens.</small>
            <?php endif; ?>
          </div>

          <div class="field">
            <label for="full_name">Full name <span>*</span></label>
            <input
              type="text"
              id="full_name"
              name="full_name"
              value="<?= e($form['full_name']) ?>"
              placeholder="e.g. Lina Chen"
              maxlength="120"
              autocomplete="name"
              required
              aria-invalid="<?= isset($errors['full_name']) ? 'true' : 'false' ?>"
              <?= isset($errors['full_name']) ? 'aria-describedby="full_name_error"' : '' ?>
            >
            <?php if (isset($errors['full_name'])): ?>
              <small class="field-error" id="full_name_error"><?= $errors['full_name'] ?></small>
            <?php endif; ?>
          </div>
        </div>
      </fieldset>

      <fieldset class="form-section">
        <legend>
          <span class="legend-number">02</span>
          <span>
            <strong>Academic information</strong>
            <small>Program, year, and current GPA</small>
          </span>
        </legend>

        <div class="form-grid form-grid-thirds">
          <div class="field field-wide">
            <label for="program">Program <span>*</span></label>
            <input
              type="text"
              id="program"
              name="program"
              value="<?= e($form['program']) ?>"
              placeholder="e.g. Software Engineering"
              maxlength="100"
              list="program-suggestions"
              required
              aria-invalid="<?= isset($errors['program']) ? 'true' : 'false' ?>"
              <?= isset($errors['program']) ? 'aria-describedby="program_error"' : '' ?>
            >
            <datalist id="program-suggestions">
              <option value="Software Engineering"></option>
              <option value="Computer Science"></option>
              <option value="Data Science"></option>
              <option value="Artificial Intelligence"></option>
              <option value="Information Security"></option>
            </datalist>
            <?php if (isset($errors['program'])): ?>
              <small class="field-error" id="program_error"><?= $errors['program'] ?></small>
            <?php endif; ?>
          </div>

          <div class="field">
            <label for="year_of_study">Year of study <span>*</span></label>
            <select id="year_of_study" name="year_of_study" required>
              <?php for ($year = 1; $year <= 4; $year++): ?>
                <option value="<?= $year ?>" <?= $form['year_of_study'] === (string) $year ? 'selected' : '' ?>>
                  <?= e(year_label($year)) ?>
                </option>
              <?php endfor; ?>
            </select>
            <?php if (isset($errors['year_of_study'])): ?>
              <small class="field-error"><?= $errors['year_of_study'] ?></small>
            <?php endif; ?>
          </div>

          <div class="field">
            <label for="gpa">Current GPA <span>*</span></label>
            <div class="input-affix">
              <input
                type="number"
                id="gpa"
                name="gpa"
                value="<?= e($form['gpa']) ?>"
                min="0"
                max="4"
                step="0.01"
                inputmode="decimal"
                placeholder="3.50"
                required
                aria-invalid="<?= isset($errors['gpa']) ? 'true' : 'false' ?>"
                <?= isset($errors['gpa']) ? 'aria-describedby="gpa_error"' : '' ?>
              >
              <span>/ 4.00</span>
            </div>
            <?php if (isset($errors['gpa'])): ?>
              <small class="field-error" id="gpa_error"><?= $errors['gpa'] ?></small>
            <?php endif; ?>
          </div>
        </div>
      </fieldset>

      <fieldset class="form-section">
        <legend>
          <span class="legend-number">03</span>
          <span>
            <strong>Contact details</strong>
            <small>How the university can reach the student</small>
          </span>
        </legend>

        <div class="form-grid">
          <div class="field">
            <label for="email">Email address <span>*</span></label>
            <input
              type="email"
              id="email"
              name="email"
              value="<?= e($form['email']) ?>"
              placeholder="student@example.com"
              maxlength="120"
              autocomplete="email"
              required
              aria-invalid="<?= isset($errors['email']) ? 'true' : 'false' ?>"
              <?= isset($errors['email']) ? 'aria-describedby="email_error"' : '' ?>
            >
            <?php if (isset($errors['email'])): ?>
              <small class="field-error" id="email_error"><?= $errors['email'] ?></small>
            <?php endif; ?>
          </div>

          <div class="field">
            <label for="phone">Phone number</label>
            <input
              type="tel"
              id="phone"
              name="phone"
              value="<?= e($form['phone']) ?>"
              placeholder="+86 138 0000 0000"
              maxlength="30"
              autocomplete="tel"
              aria-invalid="<?= isset($errors['phone']) ? 'true' : 'false' ?>"
              <?= isset($errors['phone']) ? 'aria-describedby="phone_error"' : '' ?>
            >
            <?php if (isset($errors['phone'])): ?>
              <small class="field-error" id="phone_error"><?= $errors['phone'] ?></small>
            <?php else: ?>
              <small class="field-hint">Optional. Digits, spaces, and + ( ) - . are allowed.</small>
            <?php endif; ?>
          </div>
        </div>
      </fieldset>

      <div class="form-actions">
        <a class="button button-secondary" href="index.php">Cancel</a>
        <button class="button button-primary" type="submit">
          <?= icon($isEdit ? 'check' : 'add', 18) ?>
          <span><?= $isEdit ? 'Save changes' : 'Add student' ?></span>
        </button>
      </div>
    </form>
  </div>

  <aside class="form-aside">
    <div class="aside-card">
      <span class="aside-kicker">Good to know</span>
      <h3>What happens when you save?</h3>
      <ul class="aside-list">
        <li><?= icon('check', 15) ?><span>The record is written to the MySQL container.</span></li>
        <li><?= icon('check', 15) ?><span>Student numbers and emails stay unique.</span></li>
        <li><?= icon('check', 15) ?><span>Data survives a container stop and restart because it is stored in a volume.</span></li>
      </ul>
    </div>
    <div class="aside-card aside-card-soft">
      <span class="aside-kicker">Database</span>
      <p class="aside-code">DB_HOST=<strong>db</strong></p>
      <p>The PHP container reaches MySQL through the Compose service name, not through localhost.</p>
    </div>
  </aside>
</div>

<?php require __DIR__ . '/partials/footer.php'; ?>
