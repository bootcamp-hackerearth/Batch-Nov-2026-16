-- Step 1: Select the database

USE library_practice;


-- Step 2: Drop existing books table

DROP TABLE IF EXISTS books;


-- Step 3: Recreate books table with constraints

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT,
    status VARCHAR(20) DEFAULT 'unrated',

    CONSTRAINT chk_published_year
    CHECK (published_year BETWEEN 1450 AND 2100)
);


-- Step 4: Insert one valid record
-- This record will be used to test UNIQUE constraint.
-- Status is omitted, so DEFAULT will apply.

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Harry Potter', 1997, '9780747532699', 1);


-- Step 5: Test UNIQUE constraint
-- Expected: Duplicate ISBN error.

INSERT INTO books (title, published_year, isbn)
VALUES ('Another Book', 2000, '9780747532699');


-- Step 6: Test NOT NULL constraint on title
-- Expected: Title cannot be NULL.

INSERT INTO books (title, published_year, isbn)
VALUES (NULL, 2000, '9780000000001');


-- Step 7: Test CHECK constraint
-- Expected: Published year 1200 is outside the allowed range.

INSERT INTO books (title, published_year, isbn)
VALUES ('Ancient Book', 1200, '9780000000002');


-- Step 8: Test NOT NULL constraint on ISBN
-- Expected: ISBN cannot be NULL.

INSERT INTO books (title, published_year, isbn)
VALUES ('Missing ISBN Book', 2020, NULL);


-- Step 9: Paste actual MySQL error messages below
-- after executing each invalid INSERT.

/*
Test 1 - UNIQUE constraint:
Paste actual MySQL error message here.

Test 2 - NOT NULL constraint (title):
Paste actual MySQL error message here.

Test 3 - CHECK constraint (published_year):
Paste actual MySQL error message here.

Test 4 - NOT NULL constraint (isbn):
Paste actual MySQL error message here.
*/


-- Step 10: Insert another valid record
-- Status is omitted intentionally.
-- MySQL should automatically assign 'unrated'.

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Five Point Someone', 2004, '9788129104595', 2);


-- Step 11: Verify the final records

SELECT * FROM books;


-- Step 12: Verify table structure

DESCRIBE books;
