
-- ============================================
-- ASSIGNMENT 2: WHERE - FILTERING PRECISELY
-- Database: library_practice
-- ============================================

USE library_practice;

-- ============================================
-- TASK 1: COMPARISON FILTER
-- Find books published after 2015
-- ============================================

SELECT book_id, title, published_year, author_id
FROM books
WHERE published_year > 2015;


-- ============================================
-- TASK 2: BETWEEN FILTER
-- Find books published between 2016 and 2022
-- ============================================

SELECT book_id, title, published_year, author_id
FROM books
WHERE published_year BETWEEN 2016 AND 2022;


-- ============================================
-- TASK 3: IN FILTER
-- Find books written by three specific authors
-- ============================================

SELECT book_id, title, published_year, author_id
FROM books
WHERE author_id IN (1, 2, 3);


-- ============================================
-- TASK 4: LIKE FILTER
-- Find book titles starting with the letter 'P'
-- ============================================

SELECT book_id, title, published_year, author_id
FROM books
WHERE title LIKE 'P%';


-- ============================================
-- TASK 5: IS NULL FILTER
-- First, add a nullable column to books
-- ============================================

ALTER TABLE books
ADD COLUMN description VARCHAR(255) NULL;


-- Insert a NULL description for one book
UPDATE books
SET description = NULL
WHERE book_id = 1;


-- First try using = NULL
-- This does not return NULL records because
-- NULL cannot be compared using =

SELECT book_id, title, description
FROM books
WHERE description = NULL;


-- Correct way: use IS NULL
SELECT book_id, title, description
FROM books
WHERE description IS NULL;


-- Also check records that are NOT NULL
SELECT book_id, title, description
FROM books
WHERE description IS NOT NULL;


-- ============================================
-- TASK 6: COMBINED AND / OR FILTER
-- Find books published after 2015 by author 1
-- OR books published after 2020 by author 2
-- Parentheses control the logical conditions
-- ============================================

SELECT book_id, title, published_year, author_id
FROM books
WHERE
    (published_year > 2015 AND author_id = 1)
    OR
    (published_year > 2020 AND author_id = 2);


-- ============================================
-- FINAL VERIFICATION
-- Display all books with their descriptions
-- ============================================

SELECT
    book_id,
    title,
    published_year,
    author_id,
    description
FROM books;
