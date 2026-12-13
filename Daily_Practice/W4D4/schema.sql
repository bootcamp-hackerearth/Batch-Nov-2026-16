
-- 1. CREATE DATABASE
CREATE DATABASE IF NOT EXISTS library_db;

USE library_db;


-- ==========================================
-- 2. CREATE BOOKS TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    isbn VARCHAR(20) NOT NULL,
    total_copies INT NOT NULL DEFAULT 1,

    CONSTRAINT uq_books_isbn UNIQUE (isbn),
    CONSTRAINT chk_books_copies CHECK (total_copies >= 0)
);


-- ==========================================
-- 3. CREATE MEMBERS TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    join_date DATE NOT NULL,

    CONSTRAINT uq_members_email UNIQUE (email)
);


-- ==========================================
-- 4. CREATE LOANS TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE,

    CONSTRAINT fk_loans_books
        FOREIGN KEY (book_id)
        REFERENCES books(book_id),

    CONSTRAINT fk_loans_members
        FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    CONSTRAINT chk_loan_dates
        CHECK (due_date >= loan_date),

    CONSTRAINT chk_return_date
        CHECK (
            return_date IS NULL
            OR return_date >= loan_date
        )
);


-- ==========================================
-- 5. INSERT VALID SAMPLE DATA
-- ==========================================

INSERT INTO books
(title, author, isbn, total_copies)
VALUES
('Python Basics', 'John Smith', 'ISBN001', 5),
('SQL for Beginners', 'David Lee', 'ISBN002', 3);

INSERT INTO members
(name, email, join_date)
VALUES
('Rahul', 'rahul@gmail.com', '2026-12-01'),
('Priya', 'priya@gmail.com', '2026-12-02');

INSERT INTO loans
(book_id, member_id, loan_date, due_date)
VALUES
(1, 1, '2026-12-10', '2026-12-20');


-- ==========================================
-- 6. VERIFY DATABASE AND TABLES
-- ==========================================

SHOW TABLES;

DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;

SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;

