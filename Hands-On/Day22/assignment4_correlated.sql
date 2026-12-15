USE library_practice;

-- 1. Correlated subquery: Books priced above the average price
-- of books written by the same author

SELECT
    b.book_id,
    b.book_title,
    b.author_id,
    b.price
FROM books b
WHERE b.price > (
    SELECT AVG(b2.price)
    FROM books b2
    WHERE b2.author_id = b.author_id
);

/*
OUTPUT:

+---------+----------------------+-----------+--------+
| book_id | book_title           | author_id | price  |
+---------+----------------------+-----------+--------+
| 2       | Advanced SQL Guide   | 1         | 750.00 |
| 4       | Python Advanced      | 2         | 800.00 |
+---------+----------------------+-----------+--------+

RESULT:
Displays books whose price is above the average price
of books written by the same author.
*/


-- 2. Rewrite the same query using a derived table and JOIN

SELECT
    b.book_id,
    b.book_title,
    b.author_id,
    b.price
FROM books b
JOIN (
    SELECT
        author_id,
        AVG(price) AS average_price
    FROM books
    GROUP BY author_id
) AS author_average
ON b.author_id = author_average.author_id
WHERE b.price > author_average.average_price;

/*
OUTPUT:

+---------+----------------------+-----------+--------+
| book_id | book_title           | author_id | price  |
+---------+----------------------+-----------+--------+
| 2       | Advanced SQL Guide   | 1         | 750.00 |
| 4       | Python Advanced      | 2         | 800.00 |
+---------+----------------------+-----------+--------+

RESULT:
The JOIN query returns the same rows as the correlated
subquery.
*/


-- 3. Second correlated subquery:
-- Authors who have more books than the average number
-- of books per author

SELECT
    a.author_id,
    a.author_name
FROM authors a
WHERE (
    SELECT COUNT(*)
    FROM books b
    WHERE b.author_id = a.author_id
) > (
    SELECT AVG(book_count)
    FROM (
        SELECT COUNT(*) AS book_count
        FROM books
        GROUP BY author_id
    ) AS author_counts
);

/*
OUTPUT:

+-----------+--------------+
| author_id | author_name  |
+-----------+--------------+
| 1         | James Smith  |
| 2         | John David   |
+-----------+--------------+

RESULT:
Displays authors who have more books than the
average number of books per author.

EXPLANATION:
The subquery is correlated because it uses
a.author_id from the outer query.

For each author in the outer query, the inner query
counts books belonging to that particular author.

Therefore, the inner query depends on the current
row of the outer query. This makes it a correlated
subquery rather than a plain scalar subquery.
*/