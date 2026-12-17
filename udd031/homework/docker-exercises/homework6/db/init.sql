CREATE DATABASE IF NOT EXISTS book_db;
USE book_db;

CREATE TABLE IF NOT EXISTS books (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(200) NOT NULL,
  author VARCHAR(150) NOT NULL,
  category VARCHAR(100) NOT NULL,
  year INT NOT NULL
);

INSERT INTO books (title, author, category, year) VALUES
  ('Clean Code', 'Robert C. Martin', 'Software Engineering', 2008),
  ('Introduction to Algorithms', 'Thomas H. Cormen', 'Computer Science', 2009),
  ('Database System Concepts', 'Abraham Silberschatz', 'Database', 2019);