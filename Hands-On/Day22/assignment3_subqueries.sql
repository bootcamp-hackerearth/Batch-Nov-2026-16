USE library_practice;

-- 1. Scalar subquery: Books priced above average price

SELECT book_id, book_title, price
FROM books
WHERE price > (
    SELECT AVG(price)
    FROM books
);

/*
OUTPUT :

+---------+----------------------+--------+
| book_id | book_title           | price  |
+---------+----------------------+--------+
| 2       | SQL Fundamentals     | 600.00 |
| 4       | Advanced SQL Guide   | 750.00 |
+---------+----------------------+--------+

RESULT: Displays books whose prices are above the
average price of all books.
*/


-- 2. Table subquery using IN: Books by authors from a specific country

SELECT book_id, book_title, author_id
FROM books
WHERE author_id IN (
    SELECT author_id
    FROM authors
    WHERE country = 'India'
);

/*
OUTPUT:

+---------+------------------------+-----------+
| book_id | book_title             | author_id |
+---------+------------------------+-----------+
| 1       | MySQL for Beginners    | 1         |
| 3       | Python Programming     | 2         |
+---------+------------------------+-----------+

RESULT: Displays books written by authors from India.
*/


-- 3. SELECT-list subquery: Display each book price with overall average

SELECT
    book_id,
    book_title,
    price,
    (SELECT AVG(price) FROM books) AS average_price
FROM books;

/*
OUTPUT:

+---------+----------------------+--------+---------------+
| book_id | book_title           | price  | average_price |
+---------+----------------------+--------+---------------+
| 1       | MySQL for Beginners  | 450.00 | 550.00        |
| 2       | SQL Fundamentals     | 600.00 | 550.00        |
| 3       | Python Programming   | 400.00 | 550.00        |
| 4       | Advanced SQL Guide   | 750.00 | 550.00        |
+---------+----------------------+--------+---------------+

RESULT: Displays every book with its price and
the overall average book price.
*/


-- 4. Derived table: Authors whose average book price is above 500

SELECT
    author_id,
    average_price
FROM (
    SELECT
        author_id,
        AVG(price) AS average_price
    FROM books
    GROUP BY author_id
) AS author_average
WHERE average_price > 500;

/*
OUTPUT:

+-----------+---------------+
| author_id | average_price |
+-----------+---------------+
| 1         | 600.00        |
| 2         | 750.00        |
+-----------+---------------+

RESULT: Displays authors whose average book price
is greater than 500.
*/