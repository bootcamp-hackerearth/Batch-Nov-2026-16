
-- ============================================
-- ASSIGNMENT 3: ORDER BY, LIMIT, AND OFFSET
-- Database: library_practice
-- ============================================

USE library_practice;


-- ============================================
-- TASK 1: SORT BOOKS
-- Sort by published_year DESC
-- Use title ASC as a tiebreaker
-- ============================================

SELECT
    book_id,
    title,
    published_year,
    author_id
FROM books
ORDER BY
    published_year DESC,
    title ASC;


-- ============================================
-- TASK 2: PAGINATION
-- Per page = 2
-- Order by book_id (ID)
-- ============================================

-- PAGE 1
-- LIMIT = 2
-- OFFSET = (page_number - 1) * per_page
-- OFFSET = (1 - 1) * 2 = 0

SELECT
    book_id,
    title,
    published_year,
    author_id
FROM books
ORDER BY book_id ASC
LIMIT 2 OFFSET 0;


-- PAGE 2
-- LIMIT = 2
-- OFFSET = (2 - 1) * 2 = 2

SELECT
    book_id,
    title,
    published_year,
    author_id
FROM books
ORDER BY book_id ASC
LIMIT 2 OFFSET 2;


-- PAGE 3
-- LIMIT = 2
-- OFFSET = (3 - 1) * 2 = 4

SELECT
    book_id,
    title,
    published_year,
    author_id
FROM books
ORDER BY book_id ASC
LIMIT 2 OFFSET 4;


-- ============================================
-- TASK 3: COMBINE FILTERING, SORTING,
-- AND PAGINATION
--
-- Filter: published_year > 2015
-- Sorting: published_year DESC
-- Page: 1
-- Per page: 3
--
-- OFFSET = (1 - 1) * 3 = 0
-- LIMIT = 3
-- ============================================

SELECT
    book_id,
    title,
    published_year,
    author_id
FROM books
WHERE published_year > 2015
ORDER BY published_year DESC
LIMIT 3 OFFSET 0;


-- ============================================
-- FINAL VERIFICATION
-- Display all books in ID order
-- ============================================

SELECT
    book_id,
    title,
    published_year,
    author_id
FROM books
ORDER BY book_id ASC;
