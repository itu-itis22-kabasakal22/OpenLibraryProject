-- Owner: Bora Bayram (820220318)
-- Manual MySQL foreign-key smoke test.
-- Run only after Categories, Books, Publishers and Editions exist.
-- All test data is rolled back at the end.

USE openlibrary_db;
START TRANSACTION;

INSERT INTO Books (book_id, title)
VALUES ('FK_TEST_BOOK_01', 'Temporary FK Test Book');

INSERT INTO publishers (name)
VALUES ('FK Test Publisher - Temporary');
SET @test_publisher_id = LAST_INSERT_ID();

INSERT INTO editions
    (edition_id, book_id, publisher_id, title, publish_year)
VALUES
    ('FK_TEST_EDITION_01', 'FK_TEST_BOOK_01',
     @test_publisher_id, 'Temporary FK Test Edition', 2020);

-- Both INNER JOIN and LEFT JOIN relationships should resolve.
SELECT e.edition_id, b.title AS book_title, p.name AS publisher_name
FROM editions AS e
INNER JOIN Books AS b ON b.book_id = e.book_id
LEFT JOIN publishers AS p ON p.publisher_id = e.publisher_id
WHERE e.edition_id = 'FK_TEST_EDITION_01';

-- ON DELETE SET NULL: the Edition must remain, with publisher_id set to NULL.
DELETE FROM publishers
WHERE publisher_id = @test_publisher_id;

SELECT edition_id, publisher_id,
       (publisher_id IS NULL) AS publisher_fk_set_null
FROM editions
WHERE edition_id = 'FK_TEST_EDITION_01';

-- ON DELETE RESTRICT manual check:
-- Before deleting the Edition, run the following statement separately.
-- It MUST fail with MySQL error 1451 because the Edition references the Book:
-- DELETE FROM Books WHERE book_id = 'FK_TEST_BOOK_01';

-- Remove the temporary Edition and Book, then undo the test transaction.
DELETE FROM editions WHERE edition_id = 'FK_TEST_EDITION_01';
DELETE FROM Books WHERE book_id = 'FK_TEST_BOOK_01';
ROLLBACK;
