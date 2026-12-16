<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

start_session();

$errors = [];
$data = [
    'full_name' => '',
    'email' => '',
    'phone' => '',
    'major' => '',
    'year_of_study' => '',
];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $data = student_fields_from_post();
    $errors = validate_student($data);

    if ($errors === []) {
        $fullName = $data['full_name'];
        $email = $data['email'];
        $phone = $data['phone'];
        $major = $data['major'];
        $yearOfStudy = (int) $data['year_of_study'];

        try {
            $statement = db()->prepare(
                'INSERT INTO students (full_name, email, phone, major, year_of_study) VALUES (?, ?, ?, ?, ?)'
            );
            $statement->bind_param('ssssi', $fullName, $email, $phone, $major, $yearOfStudy);
            $statement->execute();
            $statement->close();

            flash('success', 'Student "' . $fullName . '" was added successfully.');
            redirect('index.php');
        } catch (mysqli_sql_exception $exception) {
            if ((int) $exception->getCode() === 1062) {
                $errors['email'] = 'A student with this email address already exists.';
            } else {
                render_db_error($exception);
            }
        } catch (Throwable $exception) {
            render_db_error($exception);
        }
    }
}

render_header('Add Student', 'add');
?>
<section class="page-head">
    <div>
        <p class="eyebrow">Student Records</p>
        <h1>Add Student</h1>
        <p class="page-subtitle">Enter the student details below to create a new record in the database.</p>
    </div>
    <a class="btn btn-secondary" href="index.php">Back to Students</a>
</section>

<?php if ($errors !== []): ?>
    <div class="alert alert-error form-alert" role="alert">Please review the highlighted fields and try again.</div>
<?php endif; ?>

<section class="card form-card">
    <form method="post" action="add.php" novalidate>
        <div class="form-grid">
            <div class="form-group<?= isset($errors['full_name']) ? ' has-error' : '' ?>">
                <label for="full_name">Full Name <span class="required-mark" aria-hidden="true">*</span></label>
                <input type="text" id="full_name" name="full_name" value="<?= e($data['full_name']) ?>" maxlength="120" autocomplete="name" placeholder="e.g. Amina El Idrissi" required<?= isset($errors['full_name']) ? ' aria-invalid="true" aria-describedby="full_name-error"' : '' ?>>
                <?php if (isset($errors['full_name'])): ?>
                    <p class="field-error" id="full_name-error"><?= e($errors['full_name']) ?></p>
                <?php endif; ?>
            </div>

            <div class="form-group<?= isset($errors['email']) ? ' has-error' : '' ?>">
                <label for="email">Email Address <span class="required-mark" aria-hidden="true">*</span></label>
                <input type="email" id="email" name="email" value="<?= e($data['email']) ?>" maxlength="190" autocomplete="email" placeholder="name@example.com" required<?= isset($errors['email']) ? ' aria-invalid="true" aria-describedby="email-error"' : '' ?>>
                <?php if (isset($errors['email'])): ?>
                    <p class="field-error" id="email-error"><?= e($errors['email']) ?></p>
                <?php else: ?>
                    <p class="field-hint">Each student must have a unique email address.</p>
                <?php endif; ?>
            </div>

            <div class="form-group<?= isset($errors['phone']) ? ' has-error' : '' ?>">
                <label for="phone">Phone Number <span class="required-mark" aria-hidden="true">*</span></label>
                <input type="tel" id="phone" name="phone" value="<?= e($data['phone']) ?>" maxlength="30" autocomplete="tel" placeholder="+212 6 12 34 56 78" required<?= isset($errors['phone']) ? ' aria-invalid="true" aria-describedby="phone-error"' : '' ?>>
                <?php if (isset($errors['phone'])): ?>
                    <p class="field-error" id="phone-error"><?= e($errors['phone']) ?></p>
                <?php else: ?>
                    <p class="field-hint">Use digits, spaces, +, -, dots, or parentheses.</p>
                <?php endif; ?>
            </div>

            <div class="form-group<?= isset($errors['major']) ? ' has-error' : '' ?>">
                <label for="major">Major <span class="required-mark" aria-hidden="true">*</span></label>
                <input type="text" id="major" name="major" value="<?= e($data['major']) ?>" maxlength="120" list="major-options" placeholder="e.g. Computer Science" required<?= isset($errors['major']) ? ' aria-invalid="true" aria-describedby="major-error"' : '' ?>>
                <datalist id="major-options">
                    <option value="Computer Science"></option>
                    <option value="Software Engineering"></option>
                    <option value="Information Systems"></option>
                    <option value="Data Science"></option>
                    <option value="Electrical Engineering"></option>
                    <option value="Business Administration"></option>
                </datalist>
                <?php if (isset($errors['major'])): ?>
                    <p class="field-error" id="major-error"><?= e($errors['major']) ?></p>
                <?php endif; ?>
            </div>

            <div class="form-group<?= isset($errors['year_of_study']) ? ' has-error' : '' ?>">
                <label for="year_of_study">Year of Study <span class="required-mark" aria-hidden="true">*</span></label>
                <select id="year_of_study" name="year_of_study" required<?= isset($errors['year_of_study']) ? ' aria-invalid="true" aria-describedby="year_of_study-error"' : '' ?>>
                    <option value="">Select year</option>
                    <?php for ($year = 1; $year <= 6; $year++): ?>
                        <option value="<?= $year ?>"<?= $data['year_of_study'] === (string) $year ? ' selected' : '' ?>>Year <?= $year ?></option>
                    <?php endfor; ?>
                </select>
                <?php if (isset($errors['year_of_study'])): ?>
                    <p class="field-error" id="year_of_study-error"><?= e($errors['year_of_study']) ?></p>
                <?php endif; ?>
            </div>
        </div>

        <div class="form-actions">
            <button type="submit" class="btn btn-primary">Add Student</button>
            <a class="btn btn-secondary" href="index.php">Cancel</a>
        </div>
    </form>
</section>
<?php
render_footer();
