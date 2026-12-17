<?php /* Shared form fields. Expects $student array and optional $errors array. */ ?>
<?php if (!empty($errors)): ?>
  <ul class="errors">
    <?php foreach ($errors as $error): ?><li><?= h($error) ?></li><?php endforeach; ?>
  </ul>
<?php endif; ?>

<label for="full_name">Full name</label>
<input id="full_name" name="full_name" type="text" maxlength="100" required value="<?= h($student['full_name']) ?>">

<label for="email">Email</label>
<input id="email" name="email" type="email" maxlength="100" required value="<?= h($student['email']) ?>">

<label for="major">Major</label>
<input id="major" name="major" type="text" maxlength="100" required value="<?= h($student['major']) ?>">

<label for="year_of_study">Year of study</label>
<select id="year_of_study" name="year_of_study" required>
  <?php for ($y = 1; $y <= 6; $y++): ?>
    <option value="<?= $y ?>" <?= (int)$student['year_of_study'] === $y ? 'selected' : '' ?>>Year <?= $y ?></option>
  <?php endfor; ?>
</select>
