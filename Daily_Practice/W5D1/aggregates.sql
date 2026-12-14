
-- ============================================================
-- PART 1: COUNT BOOKS AND MEMBERS AND COMPUTE LOAN STATISTICS
-- ============================================================

-- Query 1: Count the total number of books.
SELECT COUNT(*) AS total_books
FROM books;


-- Query 2: Count the total number of members.
SELECT COUNT(*) AS total_members
FROM members;


-- Query 3: Calculate loan statistics.
-- Total loans, returned loans, average loan count is not implied
-- here; instead, calculate earliest and latest loan dates.
SELECT
    COUNT(*) AS total_loans,
    MIN(loan_date) AS earliest_loan,
    MAX(loan_date) AS latest_loan
FROM loans;


-- ============================================================
-- PART 2: GROUP BY AND HAVING
-- ============================================================

-- Query 4: Group books by author and count books per author.
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
ORDER BY total_books DESC;


-- Query 5: Find authors who have written more than one book.
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
HAVING COUNT(*) > 1
ORDER BY total_books DESC;


-- Query 6: Group members by their loan count.
-- Shows how many members have borrowed each number of books.
SELECT
    member_id,
    COUNT(*) AS total_loans
FROM loans
GROUP BY member_id
ORDER BY total_loans DESC;


-- Query 7: Find members who have borrowed more than 2 books.
SELECT
    member_id,
    COUNT(*) AS total_loans
FROM loans
GROUP BY member_id
HAVING COUNT(*) > 2
ORDER BY total_loans DESC;


-- ============================================================
-- PART 3: CASE - CLASSIFY LOANS
-- ============================================================

-- Query 8: Classify each loan as Returned, On Time or Overdue.
SELECT
    loan_id,
    member_id,
    book_id,
    loan_date,
    due_date,
    return_date,
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN due_date >= CURDATE() THEN 'On Time'
        ELSE 'Overdue'
    END AS loan_status
FROM loans;


-- ============================================================
-- PART 4: ADDITIONAL AGGREGATE QUERIES
-- ============================================================

-- Query 9: Count loans in each status category.
SELECT
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN due_date >= CURDATE() THEN 'On Time'
        ELSE 'Overdue'
    END AS loan_status,
    COUNT(*) AS total_loans
FROM loans
GROUP BY loan_status;


-- Query 10: Find members with their total loan counts
-- and classify their borrowing activity.
SELECT
    member_id,
    COUNT(*) AS total_loans,
    CASE
        WHEN COUNT(*) >= 5 THEN 'Frequent Borrower'
        WHEN COUNT(*) >= 2 THEN 'Regular Borrower'
        ELSE 'Occasional Borrower'
    END AS borrowing_category
FROM loans
GROUP BY member_id
ORDER BY total_loans DESC;


-- ============================================================

