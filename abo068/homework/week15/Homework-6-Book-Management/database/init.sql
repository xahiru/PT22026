-- Homework 6: Online Book Management System
-- Runs once, when the MySQL data volume is initialized.

CREATE TABLE IF NOT EXISTS books (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(150) NOT NULL,
    isbn VARCHAR(20) NOT NULL,
    category VARCHAR(80) NOT NULL,
    publication_year SMALLINT UNSIGNED NOT NULL,
    copies_total SMALLINT UNSIGNED NOT NULL,
    copies_available SMALLINT UNSIGNED NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_books_isbn (isbn),
    KEY idx_books_category (category),
    KEY idx_books_title (title),
    CONSTRAINT chk_books_year CHECK (publication_year BETWEEN 1000 AND 2100),
    CONSTRAINT chk_books_total CHECK (copies_total BETWEEN 1 AND 100),
    CONSTRAINT chk_books_available CHECK (copies_available <= copies_total)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;

INSERT INTO books
    (title, author, isbn, category, publication_year, copies_total, copies_available)
VALUES
    ('Clean Code', 'Robert C. Martin', '9780132350884', 'Software Engineering', 2008, 5, 3),
    ('The Pragmatic Programmer', 'Andrew Hunt and David Thomas', '9780135957059', 'Software Engineering', 2019, 3, 3),
    ('Designing Data-Intensive Applications', 'Martin Kleppmann', '9781449373320', 'Data Science', 2017, 4, 2),
    ('The Little Prince', 'Antoine de Saint-Exupery', '9780156012195', 'Literature', 1943, 2, 2),
    ('Norwegian Wood', 'Haruki Murakami', '9780375704024', 'Literature', 1987, 3, 1),
    ('Sapiens: A Brief History of Humankind', 'Yuval Noah Harari', '9780062316097', 'History', 2011, 4, 4),
    ('The Design of Everyday Things', 'Don Norman', '9780465050659', 'Design', 2013, 2, 0),
    ('Computer Systems: A Programmer''s Perspective', 'Randal E. Bryant and David R. O''Hallaron', '9780134092669', 'Computer Science', 2015, 3, 2);
