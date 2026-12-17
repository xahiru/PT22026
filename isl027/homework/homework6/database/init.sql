CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_number VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_code VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(120) NOT NULL,
    instructor VARCHAR(100) NOT NULL,
    credits INT NOT NULL CHECK (credits BETWEEN 1 AND 6),
    capacity INT NOT NULL CHECK (capacity > 0)
);

CREATE TABLE registrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(id)
        ON DELETE RESTRICT,
    FOREIGN KEY (course_id) REFERENCES courses(id)
        ON DELETE RESTRICT
);

INSERT INTO students (student_number, name, email)
VALUES
('ST2026001', 'Alex Morgan', 'alex@example.com'),
('ST2026002', 'Emma Wilson', 'emma@example.com'),
('ST2026003', 'Daniel Lee', 'daniel@example.com'),
('ST2026004', 'Sophia Chen', 'sophia@example.com');

INSERT INTO courses (course_code, title, instructor, credits, capacity)
VALUES
('CS301', 'Software Engineering', 'Dr. Anderson', 4, 40),
('CS302', 'Database Systems', 'Dr. Wilson', 3, 35),
('CS303', 'Deep Learning', 'Dr. Zhang', 4, 30),
('CS304', 'Computer Networks', 'Dr. Taylor', 3, 40),
('CS305', 'Web Development', 'Dr. Martin', 3, 35),
('CS306', 'Operating Systems', 'Dr. Clark', 4, 30);

INSERT INTO registrations (student_id, course_id)
VALUES
(1, 1),
(1, 3),
(2, 2),
(3, 4);
