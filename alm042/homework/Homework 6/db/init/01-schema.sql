CREATE TABLE IF NOT EXISTS tasks (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  title VARCHAR(160) NOT NULL,
  description TEXT NULL,
  priority ENUM('low', 'medium', 'high') NOT NULL DEFAULT 'medium',
  status ENUM('todo', 'in_progress', 'done') NOT NULL DEFAULT 'todo',
  due_date DATE NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO tasks (title, description, priority, status, due_date) VALUES
  ('Prepare Docker Compose presentation', 'Create the slides and run through the demo once.', 'high', 'todo', '2026-12-20'),
  ('Review PHP student management app', 'Check validation, persistence and the edit and delete flows.', 'medium', 'in_progress', '2026-12-18'),
  ('Submit week 15 homework', 'Push all folders to the alm042 branch and verify the repository.', 'high', 'todo', '2026-12-22'),
  ('Update portfolio with Docker projects', 'Add the new containerized projects to the portfolio page.', 'low', 'done', '2026-12-12'),
  ('Write README for Homework 6', 'Document the architecture, commands and screenshots.', 'medium', 'done', '2026-12-15');
