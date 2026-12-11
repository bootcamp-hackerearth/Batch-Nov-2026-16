
-- Step 1: Select database

USE library_practice;


-- Step 2: Check existing records

SELECT * FROM authors;

SELECT * FROM books;


-- Step 3: Make author_id mandatory

ALTER TABLE books
MODIFY author_id INT NOT NULL;


-- Step 4: Add foreign key constraint

-- ON DELETE RESTRICT is selected because we should
-- not delete an author while their books still exist.
-- This protects the relationship and prevents accidental
-- loss of important book records.

ALTER TABLE books
ADD CONSTRAINT fk_books_authors
FOREIGN KEY (author_id)
REFERENCES authors(id)
ON DELETE RESTRICT;


-- Step 5: Test foreign key constraint
-- This should fail because author_id 999 does not exist.

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Unknown Author Book', 2024, '9780000000099', 999);


-- Step 6: Paste the actual MySQL error message below.

/*
Test 1 - FOREIGN KEY constraint:

Paste the exact MySQL error message here.
*/


-- Step 7: Test ON DELETE RESTRICT
-- This should fail because author ID 1 has books.

DELETE FROM authors
WHERE id = 1;


-- Step 8: Paste the actual MySQL result below.

/*
Test 2 - ON DELETE RESTRICT:

Paste the exact MySQL error message here.
*/


-- Step 9: Verify authors table

SELECT * FROM authors;


-- Step 10: Verify books table

SELECT * FROM books;


-- Step 11: Confirm author 1's books still exist

SELECT *
FROM books
WHERE author_id = 1;


-- Step 12: Check complete table definition

SHOW CREATE TABLE books;
