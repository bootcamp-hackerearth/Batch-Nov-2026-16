
USE library_practice;


-- ============================================
-- TASK 1: LEFT JOIN BOOKS AND REVIEWS
-- ============================================

-- Display EVERY book, whether it has a review or not.

SELECT
    b.id AS book_id,
    b.title AS book_title,
    r.rating AS book_rating
FROM books AS b
LEFT JOIN reviews AS r
    ON b.id = r.book_id;


-- Count rows returned by LEFT JOIN.

SELECT
    COUNT(*) AS left_join_count
FROM books AS b
LEFT JOIN reviews AS r
    ON b.id = r.book_id;


-- Compare with Assignment 1 INNER JOIN count.

SELECT
    COUNT(*) AS inner_join_count
FROM books AS b
INNER JOIN reviews AS r
    ON b.id = r.book_id;


-- EXPLANATION:
-- LEFT JOIN returns every book, including books without reviews.
-- INNER JOIN returns only books having matching reviews.
-- Therefore, LEFT JOIN generally returns more rows.
-- Note: Multiple reviews for a book can produce multiple rows
-- in both joins.


-- ============================================
-- TASK 2: FIND BOOKS WITH ZERO REVIEWS
-- ============================================

-- LEFT JOIN + IS NULL pattern.
-- Returns ONLY books that have no matching review.

SELECT
    b.id AS book_id,
    b.title AS book_title
FROM books AS b
LEFT JOIN reviews AS r
    ON b.id = r.book_id
WHERE r.id IS NULL;


-- ============================================
-- TASK 3: RIGHT JOIN
-- ============================================

-- Find all books and their reviews using RIGHT JOIN.

SELECT
    b.id AS book_id,
    b.title AS book_title,
    r.rating AS book_rating
FROM reviews AS r
RIGHT JOIN books AS b
    ON r.book_id = b.id;


-- ============================================
-- EQUIVALENT LEFT JOIN
-- ============================================

-- Rewrite the RIGHT JOIN as LEFT JOIN
-- by swapping the table order.

SELECT
    b.id AS book_id,
    b.title AS book_title,
    r.rating AS book_rating
FROM books AS b
LEFT JOIN reviews AS r
    ON b.id = r.book_id;


-- Both queries return the same matching rows:
-- all books, including books without reviews.
