USE students;

CREATE TABLE IF NOT EXISTS students (
    id VARCHAR(6) PRIMARY KEY UNIQUE,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    department VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS student_id_sequence (
    sequence_name VARCHAR(50) PRIMARY KEY,
    next_id INT NOT NULL
);

INSERT INTO student_id_sequence (sequence_name, next_id)
VALUES ('students', 202601)
ON DUPLICATE KEY UPDATE sequence_name = sequence_name;
