
USE library_practice;


-- ============================================
-- TASK 1: AGGREGATE FUNCTIONS
-- COUNT, SUM, AVG, MIN, MAX
-- ============================================


-- 1.1 TOTAL NUMBER OF BOOKS

SELECT
    COUNT(*) AS total_books
FROM books;


-- 1.2 AGGREGATE FUNCTIONS ON REVIEWS

SELECT
    COUNT(*) AS total_reviews,
    COUNT(rating) AS rated_reviews,
    SUM(rating) AS total_rating_points,
    AVG(rating) AS average_rating,
    MIN(rating) AS minimum_rating,
    MAX(rating) AS maximum_rating
FROM reviews;


-- 1.3 EARLIEST AND LATEST PUBLISHED YEAR

SELECT
    MIN(published_year) AS earliest_published_year,
    MAX(published_year) AS latest_published_year
FROM books;


-- 1.4 ADD A NULL RATING IF ONE DOES NOT EXIST

-- This inserts one NULL rating only if no NULL rating
-- currently exists in the reviews table.

INSERT INTO reviews (book_id, rating)
SELECT id, NULL
FROM books
WHERE id = (SELECT MIN(id) FROM books)
AND NOT EXISTS (
    SELECT 1
    FROM reviews
    WHERE rating IS NULL
);


-- 1.5 COMPARE COUNT(*) AND COUNT(rating)

SELECT
    COUNT(*) AS total_review_rows,
    COUNT(rating) AS non_null_rating_count
FROM reviews;


-- EXPLANATION:
-- COUNT(*) counts every row, including NULL values.
-- COUNT(rating) counts only non-NULL rating values.
-- Therefore, COUNT(*) is greater when NULL ratings exist.


-- ============================================
-- TASK 2: GROUP BY AND HAVING
-- ============================================


-- 2.1 PER-AUTHOR BOOK SUMMARY

SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors AS a
LEFT JOIN books AS b
    ON a.id = b.author_id
GROUP BY
    a.id,
    a.name;


-- 2.2 ATTEMPT TO USE WHERE WITH AN AGGREGATE

-- This query produces an error because aggregate
-- functions cannot be used in WHERE.

-- Expected MySQL error:
-- ERROR 1111 (HY000): Invalid use of group function

-- Run separately to observe the error.

-- SELECT
--     a.id,
--     a.name,
--     COUNT(b.id) AS book_count
-- FROM authors AS a
-- INNER JOIN books AS b
--     ON a.id = b.author_id
-- WHERE COUNT(b.id) > 1
-- GROUP BY a.id, a.name;


-- 2.3 CORRECT QUERY USING HAVING

SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id
GROUP BY
    a.id,
    a.name
HAVING COUNT(b.id) > 1;


-- EXPLANATION:
-- WHERE filters individual rows before grouping.
-- HAVING filters groups after GROUP BY.
-- Therefore, aggregate conditions belong in HAVING.


-- ============================================
-- TASK 3: WHERE + GROUP BY + HAVING + ORDER BY
-- ============================================

-- Find authors who have at least 2 books
-- published after the year 2000.
-- Display authors with the highest qualifying
-- book count first.

SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id

-- Filter individual books first.
WHERE b.published_year > 2000

-- Group qualifying books by author.
GROUP BY
    a.id,
    a.name

-- Keep only authors with 2 or more qualifying books.
HAVING COUNT(b.id) >= 2

-- Sort by book count in descending order.
ORDER BY book_count DESC;



