-- File owner: Arda Kabasakal
-- CEN317E Weeks 3–5: executable read-only SQL examples.
-- Requires database/categories_advanced.sql.
USE openlibrary_db;

-- SELECT, LIKE, ORDER BY
SELECT category_id, name, description
FROM Categories
WHERE name LIKE '%Science%'
ORDER BY name ASC;

-- INNER JOIN: book IDs and their assigned categories
SELECT bc.book_id, c.name
FROM AllBookCategories AS bc
JOIN Categories AS c ON bc.category_id = c.category_id
ORDER BY c.name, bc.book_id;

-- IN with a multiple-value subquery
SELECT DISTINCT book_id
FROM AllBookCategories
WHERE category_id IN (
    SELECT category_id FROM Categories
    WHERE name LIKE '%Science%'
);

-- Correlated EXISTS: categories that have at least one linked book
SELECT c.category_id, c.name
FROM Categories AS c
WHERE EXISTS (
    SELECT 1 FROM AllBookCategories AS bc
    WHERE bc.category_id = c.category_id
);

-- Correlated NOT EXISTS: categories with no linked books
SELECT c.category_id, c.name
FROM Categories AS c
WHERE NOT EXISTS (
    SELECT 1 FROM AllBookCategories AS bc
    WHERE bc.category_id = c.category_id
);

-- LEFT JOIN + aggregate: count even the categories with zero books
SELECT c.name, COUNT(bc.book_id) AS book_count
FROM Categories AS c
LEFT JOIN AllBookCategories AS bc ON c.category_id = bc.category_id
GROUP BY c.category_id, c.name
ORDER BY book_count DESC;

-- GROUP BY and HAVING: categories linked to 2+ distinct books
SELECT c.name, COUNT(DISTINCT bc.book_id) AS book_count
FROM Categories AS c
JOIN AllBookCategories AS bc ON c.category_id = bc.category_id
GROUP BY c.category_id, c.name
HAVING COUNT(DISTINCT bc.book_id) >= 2
ORDER BY book_count DESC;

-- CTE: named intermediate query
WITH CategoryCounts AS (
    SELECT c.category_id, c.name,
           COUNT(bc.book_id) AS book_count
    FROM Categories AS c
    LEFT JOIN AllBookCategories AS bc ON c.category_id = bc.category_id
    GROUP BY c.category_id, c.name
)
SELECT name, book_count
FROM CategoryCounts
WHERE book_count > 0
ORDER BY book_count DESC;

-- CASE: label the categories with and without linked books
SELECT c.name,
       CASE WHEN COUNT(bc.book_id) = 0
            THEN 'Empty'
            ELSE 'Has books'
       END AS category_status
FROM Categories AS c
LEFT JOIN AllBookCategories AS bc ON c.category_id = bc.category_id
GROUP BY c.category_id, c.name;
