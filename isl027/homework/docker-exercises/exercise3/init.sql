CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_number VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    major VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO students (student_number, name, email, major) VALUES
('ST2026001', 'Alex Morgan', 'alex@example.com', 'Software Engineering'),
('ST2026002', 'Emma Wilson', 'emma@example.com', 'Computer Science'),
('ST2026003', 'Daniel Lee', 'daniel@example.com', 'Data Science');