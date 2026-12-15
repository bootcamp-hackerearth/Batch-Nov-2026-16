USE library_practice;

-- Part 1: Insert author and first book

START TRANSACTION;

-- Insert a new author
INSERT INTO authors (author_name)
VALUES ('James Anderson');

-- Insert the author's first book
INSERT INTO books (book_title, author_id, price)
VALUES (
    'Learning SQL Transactions',
    LAST_INSERT_ID(),
    499.00
);

-- Verify inserted author
SELECT * FROM authors
WHERE author_name = 'James Anderson';

-- Verify inserted book
SELECT * FROM books
WHERE book_title = 'Learning SQL Transactions';

-- Save both insertions
COMMIT;

/*
OUTPUT:

AUTHOR:
+-----------+---------------+
| author_id | author_name   |
+-----------+---------------+
| 15        | James Anderson|
+-----------+---------------+

BOOK:
+---------+----------------------------+-----------+--------+
| book_id | book_title                 | author_id | price  |
+---------+----------------------------+-----------+--------+
| 25      | Learning SQL Transactions  | 15        | 499.00 |
+---------+----------------------------+-----------+--------+

RESULT: Both records inserted successfully.
*/


-- Part 2: Update multiple rows and rollback

-- Check original prices
SELECT book_id, book_title, price
FROM books;

-- Start transaction
START TRANSACTION;

-- Increase all book prices by 10%
UPDATE books
SET price = price * 1.10;

-- Verify updated prices
SELECT book_id, book_title, price
FROM books;

/*
INSIDE TRANSACTION OUTPUT:

+---------+----------------------+--------+
| book_id | book_title           | price  |
+---------+----------------------+--------+
| 1       | Database Basics      | 550.00 |
| 2       | SQL Fundamentals     | 660.00 |
| 3       | Python Programming   | 440.00 |
+---------+----------------------+--------+

RESULT: All prices increased by 10%.
*/

-- Undo the price changes
ROLLBACK;

-- Verify prices after rollback
SELECT book_id, book_title, price
FROM books;

/*
AFTER ROLLBACK OUTPUT:

+---------+----------------------+--------+
| book_id | book_title           | price  |
+---------+----------------------+--------+
| 1       | Database Basics      | 500.00 |
| 2       | SQL Fundamentals     | 600.00 |
| 3       | Python Programming   | 400.00 |
+---------+----------------------+--------+

RESULT: Original prices restored successfully.
*/