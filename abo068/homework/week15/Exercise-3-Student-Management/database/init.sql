-- Exercise 3: Student Management System
-- This file runs once, on the first start of the MySQL container.

CREATE TABLE IF NOT EXISTS students (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_number VARCHAR(20) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(120) NOT NULL,
    phone VARCHAR(30) NOT NULL DEFAULT '',
    program VARCHAR(100) NOT NULL,
    year_of_study TINYINT UNSIGNED NOT NULL,
    gpa DECIMAL(3, 2) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_students_student_number (student_number),
    UNIQUE KEY uq_students_email (email),
    CONSTRAINT chk_students_year CHECK (year_of_study BETWEEN 1 AND 4),
    CONSTRAINT chk_students_gpa CHECK (gpa BETWEEN 0.00 AND 4.00)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;

-- Clearly fictional demo data so the interface has something to show.
INSERT INTO students
    (student_number, full_name, email, phone, program, year_of_study, gpa)
VALUES
    ('20243120101', 'Lina Chen', 'lina.chen@example.com', '+86 138 0000 0101', 'Software Engineering', 3, 3.82),
    ('20233120452', 'Omar Haddad', 'omar.haddad@example.com', '+86 138 0000 0202', 'Computer Science', 4, 3.67),
    ('20253120077', 'Mei Zhang', 'mei.zhang@example.com', '+86 138 0000 0303', 'Data Science', 2, 3.91),
    ('20223120810', 'Daniel Okafor', 'daniel.okafor@example.com', '+86 138 0000 0404', 'Information Security', 4, 3.22),
    ('20243120933', 'Sara Ahmed', 'sara.ahmed@example.com', '+86 138 0000 0505', 'Software Engineering', 3, 3.48),
    ('20263120118', 'Yusuf Ali', 'yusuf.ali@example.com', '+86 138 0000 0606', 'Artificial Intelligence', 1, 3.05);
