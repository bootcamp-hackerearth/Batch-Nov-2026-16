
-- ============================================
-- SQL JOIN ASSIGNMENT
-- ============================================

-- TASK 1: INNER JOIN
-- List every loan with member and book details

SELECT
    loans.loan_id,
    members.member_id,
    members.member_name,
    books.book_id,
    books.title,
    loans.loan_date,
    loans.return_date
FROM loans
INNER JOIN members
    ON loans.member_id = members.member_id
INNER JOIN books
    ON loans.book_id = books.book_id;


-- ============================================
-- TASK 2: LEFT JOIN + IS NULL
-- Find members who have never borrowed books

SELECT
    members.member_id,
    members.member_name,
    members.email
FROM members
LEFT JOIN loans
    ON members.member_id = loans.member_id
WHERE loans.loan_id IS NULL;


-- ============================================
-- TASK 3: SELF JOIN
-- Find different books by the same author

SELECT
    b1.book_id AS book1_id,
    b1.title AS book1_title,
    b2.book_id AS book2_id,
    b2.title AS book2_title,
    b1.author_id
FROM books b1
INNER JOIN books b2
    ON b1.author_id = b2.author_id
    AND b1.book_id < b2.book_id;


-- ============================================
-- TASK 4: FOUR-TABLE REPORT
-- Loan + Member + Book + Author

SELECT
    loans.loan_id,
    members.member_name,
    members.email,
    books.title AS book_title,
    authors.author_name,
    loans.loan_date,
    loans.return_date
FROM loans
INNER JOIN members
    ON loans.member_id = members.member_id
INNER JOIN books
    ON loans.book_id = books.book_id
INNER JOIN authors
    ON books.author_id = authors.author_id;


-- ============================================
-- END OF ASSIGNMENT
-- ============================================
