-- Step 1: Create database
CREATE DATABASE library_practice;

USE library_practice;


-- Step 2: Create authors table

-- VARCHAR(100) is used for name because author names
-- can have different lengths and 100 characters is sufficient.

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(50)
);


-- Step 3: Create books table

-- VARCHAR(200) is used for title because book titles
-- can be longer and need more character capacity.

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year YEAR,
    isbn VARCHAR(20),
    author_id INT
);


-- Step 4: Describe both tables

DESCRIBE authors;

DESCRIBE books;


-- Paste actual DESCRIBE output below as comments.


-- Step 5: Insert two authors

INSERT INTO authors (name, country)
VALUES
('J.K. Rowling', 'United Kingdom'),
('Chetan Bhagat', 'India');


-- Step 6: Insert three books

INSERT INTO books (title, published_year, isbn, author_id)
VALUES
('Harry Potter', 1997, '9780747532699', 1),
('The Casual Vacancy', 2012, '9780316228534', 1),
('Five Point Someone', 2004, '9788129104595', 2);


-- Step 7: Verify inserted records

SELECT * FROM authors;

SELECT * FROM books;
