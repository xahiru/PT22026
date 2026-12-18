-- The MySQL image runs this once on a new data volume.
CREATE TABLE students (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_code VARCHAR(16) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(254) NOT NULL UNIQUE,
    program VARCHAR(60) NOT NULL,
    study_year TINYINT UNSIGNED NOT NULL CHECK (study_year BETWEEN 1 AND 4)
) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

INSERT INTO students (student_code, full_name, email, program, study_year) VALUES
    ('ST-1001', 'Amira Farid', 'amira@example.org', 'Computer Science', 2),
    ('ST-1002', 'Daniel Chen', 'daniel@example.org', 'Business', 3),
    ('ST-1003', 'Hana Rahimi', 'hana@example.org', 'Design', 1),
    ('ST-1004', 'Leo Martins', 'leo@example.org', 'Data Science', 4),
    ('ST-1005', 'Noor Ahmadi', 'noor@example.org', 'Computer Science', 1),
    ('ST-1006', 'Sofia Khan', 'sofia@example.org', 'Design', 2);
