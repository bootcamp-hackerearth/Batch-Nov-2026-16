
-- ==================================================
-- ASSIGNMENT 4: UPDATE AND DELETE - SAFELY
-- Database: library_practice
-- ==================================================

USE library_practice;


-- ==================================================
-- PREPARATION: ADD PRICE AND STATUS COLUMNS
-- ==================================================

ALTER TABLE books
ADD COLUMN price DECIMAL(10,2) DEFAULT 0.00;

ALTER TABLE books
ADD COLUMN status VARCHAR(30) DEFAULT 'available';


-- ==================================================
-- TASK 1: UPDATE WITH THE SAFETY HABIT
-- ALWAYS SELECT BEFORE UPDATE
-- ==================================================


-- --------------------------------------------------
-- UPDATE 1: SINGLE-ROW PRICE CHANGE
-- --------------------------------------------------

-- BEFORE UPDATE: Check the target row
SELECT book_id, title, price
FROM books
WHERE book_id = 1;

-- Expected output:
-- book_id | title          | price
-- 1       | It Ends with Us | 0.00

-- UPDATE one book's price
UPDATE books
SET price = 19.99
WHERE book_id = 1;

-- AFTER UPDATE: Confirm the change
SELECT book_id, title, price
FROM books
WHERE book_id = 1;

-- Expected output:
-- book_id | title          | price
-- 1       | It Ends with Us | 19.99


-- --------------------------------------------------
-- UPDATE 2: MULTI-COLUMN UPDATE ON ONE ROW
-- --------------------------------------------------

-- BEFORE UPDATE: Check the target row
SELECT book_id, title, price, status
FROM books
WHERE book_id = 2;

-- Expected output:
-- book_id | title | price | status
-- 2       | Verity | 0.00 | available

-- Update multiple columns in one statement
UPDATE books
SET
    price = 15.99,
    status = 'featured'
WHERE book_id = 2;

-- AFTER UPDATE: Confirm both changes
SELECT book_id, title, price, status
FROM books
WHERE book_id = 2;

-- Expected output:
-- book_id | title | price | status
-- 2       | Verity | 15.99 | featured


-- --------------------------------------------------
-- UPDATE 3: BATCH UPDATE
-- Update several books belonging to author_id 2
-- --------------------------------------------------

-- BEFORE UPDATE: Check all target rows
SELECT book_id, title, price, status, author_id
FROM books
WHERE author_id = 2;

-- Expected output:
-- 3 | Malibu Rising       | 0.00 | available | 2
-- 4 | Carrie Soto Is Back | 0.00 | available | 2

-- Update multiple matching rows
UPDATE books
SET
    price = 12.99,
    status = 'available'
WHERE author_id = 2;

-- AFTER UPDATE: Confirm all affected rows
SELECT book_id, title, price, status, author_id
FROM books
WHERE author_id = 2;

-- Expected output:
-- 3 | Malibu Rising       | 12.99 | available | 2
-- 4 | Carrie Soto Is Back | 12.99 | available | 2


-- ==================================================
-- TASK 1.2: DANGEROUS UPDATE DEMONSTRATION
-- USE A PRACTICE COPY ONLY
-- NEVER USE YOUR REAL BOOKS TABLE
-- ==================================================

-- Create a separate practice copy
DROP TABLE IF EXISTS books_update_practice;

CREATE TABLE books_update_practice LIKE books;

INSERT INTO books_update_practice
    (book_id, title, published_year, author_id, price, status)
SELECT
    book_id, title, published_year, author_id, price, status
FROM books;

-- Check practice copy before the dangerous update
SELECT book_id, title, price
FROM books_update_practice;

-- Start transaction
START TRANSACTION;

-- DANGEROUS UPDATE: WHERE 1=1 affects every row
UPDATE books_update_practice
SET price = 999.99
WHERE 1=1;

-- Check what happened
SELECT book_id, title, price
FROM books_update_practice;

-- Expected result:
-- Every row now has price = 999.99

-- Immediately undo the demonstration
ROLLBACK;

-- Verify that original prices are restored
SELECT book_id, title, price
FROM books_update_practice;

-- Caution:
-- WHERE 1=1 matches every row in the table.
-- An UPDATE without WHERE also affects every row.
-- Always SELECT the target records before UPDATE.
-- ROLLBACK works here because the table uses
-- a transactional storage engine such as InnoDB.


-- ==================================================
-- TASK 2: DELETE AND FOREIGN KEYS
-- ==================================================


-- --------------------------------------------------
-- DELETE 1: SELECT BEFORE DELETE
-- Delete one book using its ID
-- --------------------------------------------------

-- BEFORE DELETE: Check the target row
SELECT book_id, title, published_year, author_id
FROM books
WHERE book_id = 5;

-- Expected output:
-- 5 | Project Hail Mary | 2021 | 3

-- Delete the selected book
DELETE FROM books
WHERE book_id = 5;

-- AFTER DELETE: Confirm deletion
SELECT book_id, title, published_year, author_id
FROM books
WHERE book_id = 5;

-- Expected output:
-- Empty result set (0 rows)


-- --------------------------------------------------
-- DELETE 2: FOREIGN KEY RESTRICTION TEST
-- Try deleting an author who has books
-- --------------------------------------------------

-- BEFORE DELETE: Check parent author
SELECT author_id, name, country
FROM authors
WHERE author_id = 1;

-- Expected output:
-- 1 | Colleen Hoover | USA

-- Check child records referencing this author
SELECT book_id, title, author_id
FROM books
WHERE author_id = 1;

-- Expected output:
-- 1 | It Ends with Us | 1
-- 2 | Verity          | 1

-- ATTEMPT TO DELETE PARENT ROW
DELETE FROM authors
WHERE author_id = 1;

-- Expected result with the default RESTRICT /
-- NO ACTION foreign-key behaviour:
--
-- ERROR 1451:
-- Cannot delete or update a parent row:
-- a foreign key constraint fails.
--
-- The author cannot be deleted because books
-- still reference author_id = 1.
--
-- Run the following SELECT queries separately
-- after the failed DELETE to confirm the result.

-- Check whether parent author still exists
SELECT author_id, name, country
FROM authors
WHERE author_id = 1;

-- Expected output:
-- 1 | Colleen Hoover | USA

-- Check whether child books still exist
SELECT book_id, title, author_id
FROM books
WHERE author_id = 1;

-- Expected output:
-- 1 | It Ends with Us | 1
-- 2 | Verity          | 1


-- ==================================================
-- STRETCH TASK: UPDATE USING CASE
-- Classify books based on published year
-- ==================================================

-- BEFORE UPDATE
SELECT book_id, title, published_year, status
FROM books;

-- Update status using CASE
UPDATE books
SET status =
    CASE
        WHEN published_year < 2000 THEN 'classic'
        ELSE 'modern'
    END;

-- AFTER UPDATE
SELECT book_id, title, published_year, status
FROM books;

-- Expected result:
-- Books published before 2000 = classic
-- Books published in or after 2000 = modern


-- ==================================================
-- FINAL VERIFICATION
-- ==================================================

-- Verify all books
SELECT
    book_id,
    title,
    published_year,
    author_id,
    price,
    status
FROM books
ORDER BY book_id;

-- Verify all authors
SELECT author_id, name, country
FROM authors
ORDER BY author_id;

-- Verify the practice copy was restored
SELECT book_id, title, price
FROM books_update_practice
ORDER BY book_id;

-- END OF ASSIGNMENT 4
