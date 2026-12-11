
-- Step 1: Select database

USE library_practice;


-- Step 2: Check existing data

SELECT * FROM books;


-- ============================================
-- TASK 1: EVOLVE AN EXISTING SCHEMA
-- ============================================


-- Step 3: Add publisher column

ALTER TABLE books
ADD COLUMN publisher VARCHAR(100);

-- Verify new column and existing records

DESCRIBE books;

SELECT * FROM books;


-- Step 4: Modify existing title column

-- Increase title length from VARCHAR(200) to VARCHAR(250).
-- Keep NOT NULL constraint.

ALTER TABLE books
MODIFY COLUMN title VARCHAR(250) NOT NULL;

-- Verify modified column and existing records

DESCRIBE books;

SELECT * FROM books;


-- Step 5: Add a temporary practice column

ALTER TABLE books
ADD COLUMN practice_notes VARCHAR(100);

-- Verify the new column

DESCRIBE books;

SELECT * FROM books;


-- Step 6: Drop the temporary practice column

ALTER TABLE books
DROP COLUMN practice_notes;

-- Verify the column was removed and data survived

DESCRIBE books;

SELECT * FROM books;


-- ============================================
-- TASK 2: CREATE INDEXES
-- ============================================


-- Step 7: Create an index involving the foreign key

-- author_id is used to find books belonging to an author.
-- Including it as the first column helps author-based searches.

CREATE INDEX idx_books_author_year
ON books(author_id, published_year);


-- Step 8: Create an index on published_year

-- published_year is useful for filtering books by publication year.
-- This index can improve searches using the year column.

CREATE INDEX idx_books_published_year
ON books(published_year);


-- Step 9: Verify all indexes

SHOW INDEX FROM books;


-- Step 10: Verify final table structure

DESCRIBE books;


-- Step 11: Verify final records

SELECT * FROM books;
