-- Homework 6: schema + a few sample rows.
-- Runs ONCE, automatically, the first time the MySQL container starts with an
-- empty data volume (docker-entrypoint-initdb.d). After that the data lives in
-- the named volume "db_data" and survives restarts.

CREATE TABLE IF NOT EXISTS tasks (
    id          INT UNSIGNED  NOT NULL AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(120)  NOT NULL,
    description VARCHAR(1000) NOT NULL DEFAULT '',
    priority    ENUM('low','medium','high') NOT NULL DEFAULT 'medium',
    due_date    DATE          NULL,
    completed   TINYINT(1)    NOT NULL DEFAULT 0,
    created_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_tasks_completed (completed),
    INDEX idx_tasks_due (due_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO tasks (title, description, priority, due_date, completed) VALUES
    ('Read the Docker Compose documentation', 'Services, networks, volumes and healthchecks.', 'high',   CURDATE() + INTERVAL 1 DAY, 0),
    ('Finish Homework 6 screenshots',         'Containers, browser, logs and persistence test.', 'medium', CURDATE() + INTERVAL 2 DAY, 0),
    ('Open the Pull Request for week 15',     'Only files inside my own folder.',                'low',    CURDATE() + INTERVAL 3 DAY, 0);
