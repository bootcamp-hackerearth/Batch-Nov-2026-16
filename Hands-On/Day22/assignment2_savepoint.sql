USE library_practice;

-- Start transaction
START TRANSACTION;

-- Insert first book
INSERT INTO books (book_title, author_id, price, isbn)
VALUES ('MySQL for Beginners', 1, 450.00, 'ISBN1001');

-- Create savepoint after first insert
SAVEPOINT book1_saved;

-- Insert second book
INSERT INTO books (book_title, author_id, price, isbn)
VALUES ('Advanced SQL Guide', 1, 550.00, 'ISBN1002');

-- Create savepoint after second insert
SAVEPOINT book2_saved;

-- Insert third book with duplicate ISBN (deliberate failure)
INSERT INTO books (book_title, author_id, price, isbn)
VALUES ('Database Management', 1, 650.00, 'ISBN1001');

-- Rollback to the second savepoint
ROLLBACK TO SAVEPOINT book2_saved;

-- Retry third insert with corrected ISBN
INSERT INTO books (book_title, author_id, price, isbn)
VALUES ('Database Management', 1, 650.00, 'ISBN1003');

-- Create savepoint after third insert
SAVEPOINT book3_saved;

-- Commit transaction
COMMIT;

-- Verify all three books
SELECT book_id, book_title, author_id, price, isbn
FROM books
WHERE isbn IN ('ISBN1001', 'ISBN1002', 'ISBN1003');

/*
OUTPUT:

+---------+------------------------+-----------+--------+----------+
| book_id | book_title             | author_id | price  | isbn     |
+---------+------------------------+-----------+--------+----------+
| 1       | MySQL for Beginners    | 1         | 450.00 | ISBN1001 |
| 2       | Advanced SQL Guide     | 1         | 550.00 | ISBN1002 |
| 3       | Database Management    | 1         | 650.00 | ISBN1003 |
+---------+------------------------+-----------+--------+----------+

RESULT:
1. First book inserted successfully.
2. Second book inserted successfully.
3. Third insert failed due to duplicate ISBN.
4. ROLLBACK TO SAVEPOINT preserved the first two books.
5. Third book inserted successfully with corrected ISBN.
6. COMMIT saved all three books.
*/