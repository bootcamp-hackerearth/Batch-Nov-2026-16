
-- ============================================
-- ASSIGNMENT 1: INSERT AND SELECT BASICS
-- Database: library_practice
-- ============================================

-- Step 1: Create and select database
CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

-- Step 2: Create authors table
CREATE TABLE IF NOT EXISTS authors (
    author_id INT PRIMARY KEY,
    name VARCHAR(100),
    country VARCHAR(100)
);

-- Step 3: Create books table
CREATE TABLE IF NOT EXISTS books (
    book_id INT PRIMARY KEY,
    title VARCHAR(150),
    published_year INT,
    author_id INT,
    FOREIGN KEY (author_id) REFERENCES authors(author_id)
);

-- Step 4: Insert 3 authors individually
INSERT INTO authors (author_id, name, country)
VALUES (1, 'Colleen Hoover', 'USA');

INSERT INTO authors (author_id, name, country)
VALUES (2, 'Taylor Jenkins Reid', 'USA');

INSERT INTO authors (author_id, name, country)
VALUES (3, 'Andy Weir', 'USA');

-- Step 5: Insert 5 books using ONE multi-row INSERT
INSERT INTO books (book_id, title, published_year, author_id)
VALUES
(1, 'It Ends with Us', 2016, 1),
(2, 'Verity', 2018, 1),
(3, 'Malibu Rising', 2021, 2),
(4, 'Carrie Soto Is Back', 2022, 2),
(5, 'Project Hail Mary', 2021, 3);

-- Step 6: SELECT all columns explicitly
SELECT book_id, title, published_year, author_id
FROM books;

-- Step 7: SELECT with computed and aliased column
SELECT
    title,
    published_year,
    CASE
        WHEN published_year > 2020 THEN 'Yes'
        ELSE 'No'
    END AS is_recent
FROM books;

-- Step 8: SELECT DISTINCT on repeated values
SELECT DISTINCT author_id
FROM books;

-- Step 9: Create books_shortlist table
CREATE TABLE books_shortlist LIKE books;

-- Step 10: Populate shortlist using INSERT...SELECT
-- Only books published after 2020 are inserted
INSERT INTO books_shortlist
    (book_id, title, published_year, author_id)
SELECT
    book_id, title, published_year, author_id
FROM books
WHERE published_year > 2020;

-- Step 11: Verify authors
SELECT author_id, name, country
FROM authors;

-- Step 12: Verify all books
SELECT book_id, title, published_year, author_id
FROM books;

-- Step 13: Verify shortlisted books
SELECT book_id, title, published_year, author_id
FROM books_shortlist;
