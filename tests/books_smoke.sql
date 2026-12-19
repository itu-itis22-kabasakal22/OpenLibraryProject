-- Run after database/books_schema.sql in a test database.
-- Each SELECT should return 1. Roll back the sample data at the end.
USE openlibrary_db;
START TRANSACTION;

INSERT INTO Books (book_id, title, first_publish_year)
VALUES ('TEST_BOOK_001', 'Sample Work', 1999);

SELECT COUNT(*) AS found_by_title
FROM Books
WHERE book_id = 'TEST_BOOK_001' AND title LIKE 'Sample%';

UPDATE Books SET title = 'Revised Work' WHERE book_id = 'TEST_BOOK_001';
SELECT COUNT(*) AS updated
FROM Books
WHERE book_id = 'TEST_BOOK_001' AND title = 'Revised Work';

DELETE FROM Books WHERE book_id = 'TEST_BOOK_001';
SELECT ROW_COUNT() AS deleted;

ROLLBACK;
