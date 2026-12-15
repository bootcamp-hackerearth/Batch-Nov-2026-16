
-- ============================================
-- ASSIGNMENT 1: INNER JOIN
-- Database: library_practice
-- ============================================

USE library_practice;


-- ============================================
-- TASK 1: INNER JOIN AUTHORS AND BOOKS
-- ============================================

-- Display each book title with its author's name.

SELECT
    b.title AS book_title,
    a.name AS author_name
FROM books AS b
INNER JOIN authors AS a
    ON b.author_id = a.id;


-- ============================================
-- TASK 2: CREATE REVIEWS TABLE
-- ============================================

-- Create reviews table with a foreign key
-- referencing books(id).

CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    rating INT,
    FOREIGN KEY (book_id) REFERENCES books(id)
);


-- Insert reviews for a few books.
-- Some books will remain without reviews.

INSERT INTO reviews (book_id, rating)
SELECT
    id,
    CASE
        WHEN id % 2 = 0 THEN 5
        ELSE 4
    END AS rating
FROM books
ORDER BY id
LIMIT 3;


-- ============================================
-- THREE-TABLE INNER JOIN
-- AUTHORS -> BOOKS -> REVIEWS
-- ============================================

SELECT
    a.name AS author_name,
    b.title AS book_title,
    r.rating AS book_rating
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id
INNER JOIN reviews AS r
    ON b.id = r.book_id;


-- ============================================
-- TASK 3: COUNT AND COMPARE
-- ============================================

-- Count rows returned by the three-table INNER JOIN.

SELECT
    COUNT(*) AS three_table_join_count
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id
INNER JOIN reviews AS r
    ON b.id = r.book_id;


-- Count all books in the books table.

SELECT
    COUNT(*) AS total_books
FROM books;


-- EXPLANATION:
-- INNER JOIN returns only books that have matching reviews.
-- Therefore, books without reviews are excluded.
-- The three-table JOIN count will generally be smaller
-- than COUNT(*) FROM books.
--
-- If every book has exactly one review, both counts
-- will be equal.
-- If a book has multiple reviews, it can appear multiple
-- times in the JOIN result.
