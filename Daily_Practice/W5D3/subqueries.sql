
-- ============================================
-- SQL SUBQUERIES ASSIGNMENT
-- Database: library_db
-- ============================================

USE library_db;


-- ============================================
-- TASK 1: SCALAR SUBQUERY
-- Find books borrowed more than average
-- ============================================

SELECT
    books.book_id,
    books.title,
    COUNT(loans.loan_id) AS total_borrowed
FROM books
INNER JOIN loans
    ON books.book_id = loans.book_id
GROUP BY books.book_id, books.title
HAVING COUNT(loans.loan_id) >
(
    SELECT AVG(borrow_count)
    FROM (
        SELECT COUNT(loan_id) AS borrow_count
        FROM loans
        GROUP BY book_id
    ) AS book_counts
);


-- ============================================
-- TASK 2: EXISTS
-- Find members with an active loan
-- ============================================

SELECT
    members.member_id,
    members.member_name,
    members.email
FROM members
WHERE EXISTS
(
    SELECT 1
    FROM loans
    WHERE loans.member_id = members.member_id
    AND loans.return_date IS NULL
);


-- ============================================
-- TASK 3: CORRELATED SUBQUERY
-- Find each member's latest loan
-- ============================================

SELECT
    members.member_id,
    members.member_name,
    loans.loan_id,
    loans.book_id,
    loans.loan_date
FROM members
INNER JOIN loans
    ON members.member_id = loans.member_id
WHERE loans.loan_date =
(
    SELECT MAX(l2.loan_date)
    FROM loans l2
    WHERE l2.member_id = members.member_id
);


-- ============================================
-- TASK 4: WITH (CTE)
-- REPORT 1: Member loan report
-- ============================================

WITH member_loans AS
(
    SELECT
        members.member_id,
        members.member_name,
        COUNT(loans.loan_id) AS total_loans
    FROM members
    LEFT JOIN loans
        ON members.member_id = loans.member_id
    GROUP BY
        members.member_id,
        members.member_name
)
SELECT *
FROM member_loans;


-- ============================================
-- TASK 4: WITH (CTE)
-- REPORT 2: Book borrowing report
-- ============================================

WITH book_loans AS
(
    SELECT
        books.book_id,
        books.title,
        authors.author_name,
        COUNT(loans.loan_id) AS total_borrowed
    FROM books
    INNER JOIN authors
        ON books.author_id = authors.author_id
    LEFT JOIN loans
        ON books.book_id = loans.book_id
    GROUP BY
        books.book_id,
        books.title,
        authors.author_name
)
SELECT *
FROM book_loans
ORDER BY total_borrowed DESC;
