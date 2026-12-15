
-- ============================================
-- ASSIGNMENT 3: SELF JOIN
-- Database: library_practice
-- ============================================

USE library_practice;


-- ============================================
-- TASK 1: ADD SELF-REFERENCING FOREIGN KEY
-- ============================================

-- Add mentor_id column to authors.
-- An author can have one mentor or no mentor.

ALTER TABLE authors
ADD COLUMN mentor_id INT NULL,
ADD CONSTRAINT fk_author_mentor
FOREIGN KEY (mentor_id)
REFERENCES authors(id)
ON DELETE SET NULL;


-- ============================================
-- TASK 2: ASSIGN MENTOR RELATIONSHIPS
-- ============================================

-- First, check existing authors.

SELECT id, name, mentor_id
FROM authors;


-- Assign the second author to be mentored by the first.
-- Assign the third author to be mentored by the first.

UPDATE authors
SET mentor_id = (SELECT id FROM (
    SELECT id FROM authors ORDER BY id LIMIT 1
) AS first_author)
WHERE id = (
    SELECT id FROM (
        SELECT id FROM authors ORDER BY id LIMIT 1 OFFSET 1
    ) AS second_author
);


UPDATE authors
SET mentor_id = (SELECT id FROM (
    SELECT id FROM authors ORDER BY id LIMIT 1
) AS first_author)
WHERE id = (
    SELECT id FROM (
        SELECT id FROM authors ORDER BY id LIMIT 1 OFFSET 2
    ) AS third_author
);


-- Check the updated mentor relationships.

SELECT id, name, mentor_id
FROM authors;


-- ============================================
-- TASK 3: SELF JOIN WITHOUT ALIASES
-- ============================================

-- Attempt the query without table aliases.
-- This query produces an ambiguity error because
-- both references to authors contain the id column.
--
-- Expected MySQL error:
-- ERROR 1052 (23000): Column 'id' in field list is ambiguous
--
-- Run the following query separately to observe the error.

-- SELECT id, name
-- FROM authors
-- INNER JOIN authors
-- ON authors.mentor_id = authors.id;


-- ============================================
-- SELF JOIN WITH TWO ALIASES
-- ============================================

-- List every author and their mentor.
-- LEFT JOIN ensures authors without mentors also appear.

SELECT
    author.id AS author_id,
    author.name AS author_name,
    mentor.name AS mentor_name
FROM authors AS author
LEFT JOIN authors AS mentor
    ON author.mentor_id = mentor.id
ORDER BY author.id;


-- ============================================
-- END OF ASSIGNMENT 3
-- ============================================
