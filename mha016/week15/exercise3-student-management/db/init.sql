-- Student Management System - initial schema and sample data.
-- The official MySQL image executes this file on the first start of the
-- database container, once the data volume has been created.

CREATE TABLE IF NOT EXISTS students (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(190) NOT NULL,
    phone VARCHAR(30) NOT NULL,
    major VARCHAR(120) NOT NULL,
    year_of_study TINYINT UNSIGNED NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_students_email (email),
    CONSTRAINT chk_students_year_of_study CHECK (year_of_study BETWEEN 1 AND 6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO students (full_name, email, phone, major, year_of_study) VALUES
    ('Amina El Idrissi', 'amina.elidrissi@example.com', '+212 6 12 34 56 78', 'Computer Science', 2),
    ('Youssef Benali', 'youssef.benali@example.com', '+212 6 98 76 54 32', 'Software Engineering', 3),
    ('Sofia Marzouk', 'sofia.marzouk@example.com', '+212 6 55 44 33 22', 'Information Systems', 1);
