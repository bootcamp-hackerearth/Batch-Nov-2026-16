

USE library_db;


-- ==========================================
-- TASK 1: INSERT SEED DATA INTO ALL TABLES
-- ==========================================

-- BOOKS
INSERT INTO books
(title, author, isbn, total_copies)
VALUES
('Python Basics', 'John Smith', 'ISBN101', 5),
('SQL for Beginners', 'David Lee', 'ISBN102', 3),
('Flask Development', 'Robert Brown', 'ISBN103', 4),
('Java Programming', 'James Wilson', 'ISBN104', 6),
('Database Design', 'Michael Clark', 'ISBN105', 2);


-- MEMBERS
INSERT INTO members
(name, email, join_date)
VALUES
('Rahul', 'rahul101@gmail.com', '2026-12-01'),
('Priya', 'priya101@gmail.com', '2026-12-02'),
('Amit', 'amit101@gmail.com', '2026-12-03'),
('Sneha', 'sneha101@gmail.com', '2026-12-04'),
('Vikram', 'vikram101@gmail.com', '2026-12-05');


-- LOANS
INSERT INTO loans
(book_id, member_id, loan_date, due_date, return_date)
VALUES
(1, 1, '2026-12-06', '2026-12-20', NULL),
(2, 2, '2026-12-07', '2026-12-21', NULL),
(3, 3, '2026-12-08', '2026-12-22', '2026-12-15'),
(4, 4, '2026-12-09', '2026-12-23', NULL),
(5, 5, '2026-12-10', '2026-12-24', '2026-12-18');


-- ==========================================
-- TASK 2: WRITE 10 SELECT QUERIES
-- ==========================================

-- QUERY 1: Display all books
SELECT * FROM books;


-- QUERY 2: Display all members
SELECT * FROM members;


-- QUERY 3: Display all loans
SELECT * FROM loans;


-- QUERY 4: Find books with more than 3 copies
SELECT *
FROM books
WHERE total_copies > 3;


-- QUERY 5: Find members who joined after December 2
SELECT *
FROM members
WHERE join_date > '2026-12-02';


-- QUERY 6: Find books written by John Smith
SELECT *
FROM books
WHERE author = 'John Smith';


-- QUERY 7: Display active loans (not returned)
SELECT *
FROM loans
WHERE return_date IS NULL;


-- QUERY 8: Display loan details with book titles
SELECT
    loans.loan_id,
    books.title,
    loans.loan_date,
    loans.due_date,
    loans.return_date
FROM loans
JOIN books
ON loans.book_id = books.book_id;


-- QUERY 9: Display loan details with member names
SELECT
    loans.loan_id,
    members.name,
    members.email,
    loans.loan_date,
    loans.due_date
FROM loans
JOIN members
ON loans.member_id = members.member_id;


-- QUERY 10: Count total loans for each book
SELECT
    books.title,
    COUNT(loans.loan_id) AS total_loans
FROM books
LEFT JOIN loans
ON books.book_id = loans.book_id
GROUP BY books.book_id, books.title;


-- ==========================================
-- TASK 3: LOAN TRANSACTION WITH FORCED ERROR
-- ==========================================

-- Check initial loan count
SELECT COUNT(*) AS loans_before
FROM loans;


-- Start transaction
START TRANSACTION;


-- Step 1: Insert a valid loan
INSERT INTO loans
(book_id, member_id, loan_date, due_date)
VALUES
(1, 2, '2026-12-11', '2026-12-25');


-- Step 2: Force an error using an invalid book_id
-- This violates the foreign key constraint.

INSERT INTO loans
(book_id, member_id, loan_date, due_date)
VALUES
(999, 2, '2026-12-11', '2026-12-25');


-- Step 3: Roll back the transaction
-- Execute this statement after the forced error.
ROLLBACK;


-- ==========================================
-- TASK 4: VERIFY ROLLBACK
-- ==========================================

-- Check loan count after rollback
SELECT COUNT(*) AS loans_after
FROM loans;


-- Verify the loan inserted in this transaction
-- was also removed.
SELECT *
FROM loans
WHERE loan_date = '2026-12-11'
AND member_id = 2
AND book_id = 1;


-- Display all loans after rollback
SELECT * FROM loans;

