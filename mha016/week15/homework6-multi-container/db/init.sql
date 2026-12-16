-- ============================================================================
-- Student Course Registration System - database schema and seed data
-- Executed automatically by the MySQL container on its first start
-- (mounted at /docker-entrypoint-initdb.d/init.sql).
-- ============================================================================

CREATE DATABASE IF NOT EXISTS course_reg
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE course_reg;

-- ---------------------------------------------------------------------------
-- Tables
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS students (
    id             INT UNSIGNED   NOT NULL AUTO_INCREMENT,
    full_name      VARCHAR(120)   NOT NULL,
    email          VARCHAR(190)   NOT NULL,
    student_number VARCHAR(40)    NOT NULL,
    major          VARCHAR(120)   NOT NULL,
    created_at     TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_students_email (email),
    UNIQUE KEY uq_students_number (student_number)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS courses (
    id          INT UNSIGNED      NOT NULL AUTO_INCREMENT,
    course_code VARCHAR(20)       NOT NULL,
    title       VARCHAR(150)      NOT NULL,
    credits     TINYINT UNSIGNED  NOT NULL DEFAULT 3,
    capacity    SMALLINT UNSIGNED NOT NULL DEFAULT 30,
    instructor  VARCHAR(120)      NOT NULL,
    created_at  TIMESTAMP         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_courses_code (course_code)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS registrations (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id    INT UNSIGNED NOT NULL,
    course_id     INT UNSIGNED NOT NULL,
    registered_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_registrations_student_course (student_id, course_id),
    KEY idx_registrations_course (course_id),
    CONSTRAINT fk_registrations_student
        FOREIGN KEY (student_id) REFERENCES students (id)
        ON DELETE CASCADE,
    CONSTRAINT fk_registrations_course
        FOREIGN KEY (course_id) REFERENCES courses (id)
        ON DELETE CASCADE
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------------
-- Seed data (sample records; safe to remove for a blank start)
-- ---------------------------------------------------------------------------

INSERT INTO students (id, full_name, email, student_number, major) VALUES
    (1, 'Amina El Idrissi', 'amina.elidrissi@student.university.edu', '20243120001', 'Computer Science'),
    (2, 'Youssef Benali', 'youssef.benali@student.university.edu', '20243120002', 'Software Engineering'),
    (3, 'Salma Ait Lahcen', 'salma.aitlahcen@student.university.edu', '20243120003', 'Data Science'),
    (4, 'Omar Chraibi', 'omar.chraibi@student.university.edu', '20243120004', 'Computer Science'),
    (5, 'Nadia Bouzid', 'nadia.bouzid@student.university.edu', '20243120005', 'Information Systems');

INSERT INTO courses (id, course_code, title, credits, capacity, instructor) VALUES
    (1, 'CS101', 'Introduction to Programming', 4, 30, 'Dr. Karim Haddad'),
    (2, 'MATH201', 'Discrete Mathematics', 3, 25, 'Prof. Leila Mansouri'),
    (3, 'DB301', 'Database Systems', 4, 20, 'Dr. Samira Fassi'),
    (4, 'WEB210', 'Web Application Development', 3, 35, 'Mr. Mehdi Alaoui');

INSERT INTO registrations (student_id, course_id) VALUES
    (1, 1),
    (2, 2),
    (3, 3);
