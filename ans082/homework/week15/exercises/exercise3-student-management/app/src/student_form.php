<?php
// Shared form fields. Expects $values (array), $errors (array), $submitLabel (string).
?>
<?php if (!empty($errors)): ?>
  <div class="msg error"><ul>
    <?php foreach ($errors as $err): ?><li><?= h($err) ?></li><?php endforeach; ?>
  </ul></div>
<?php endif; ?>
<form method="post" class="card form">
  <input type="hidden" name="csrf" value="<?= h(csrf_token()) ?>">
  <label>Student ID
    <input name="student_id" value="<?= h($values['student_id'] ?? '') ?>" maxlength="20" required>
  </label>
  <label>Full name
    <input name="full_name" value="<?= h($values['full_name'] ?? '') ?>" maxlength="100" required>
  </label>
  <label>Email
    <input type="email" name="email" value="<?= h($values['email'] ?? '') ?>" maxlength="120" required>
  </label>
  <label>Course
    <input name="course" value="<?= h($values['course'] ?? '') ?>" maxlength="100" required>
  </label>
  <label>Year of study (1-6)
    <input type="number" name="year_of_study" min="1" max="6" value="<?= h((string) ($values['year_of_study'] ?? '')) ?>" required>
  </label>
  <div class="actions">
    <button class="btn" type="submit"><?= h($submitLabel) ?></button>
    <a class="btn ghost" href="index.php">Cancel</a>
  </div>
</form>
