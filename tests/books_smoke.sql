-- Mehmet Zeytin - 820240722
USE openlibrary_db;
START TRANSACTION;

INSERT INTO Categories (category_id, name)
VALUES (-1, 'Test Category');

INSERT INTO Books (book_id, primary_category_id, title)
VALUES ('TEST_BOOK_01', -1, 'Sample Work');

SELECT b.title, c.name
FROM Books b
JOIN Categories c ON c.category_id = b.primary_category_id
WHERE b.book_id = 'TEST_BOOK_01' AND b.title LIKE 'Sample%';

UPDATE Books SET title = 'Revised Work' WHERE book_id = 'TEST_BOOK_01';
SELECT title FROM Books WHERE book_id = 'TEST_BOOK_01';

DELETE FROM Categories WHERE category_id = -1;
SELECT title, primary_category_id FROM Books WHERE book_id = 'TEST_BOOK_01';

DELETE FROM Books WHERE book_id = 'TEST_BOOK_01';
SELECT COUNT(*) FROM Books WHERE book_id = 'TEST_BOOK_01';

ROLLBACK;
