-- Arda Uruş | 820230318 | Reviews
-- Run in a fresh test connection after loading the sample Books data.
-- The INSERT fails if the example book does not exist and the FK is installed.
-- Run in the selected schema. Check SELECT DATABASE() first.
START TRANSACTION;
INSERT INTO Reviews (book_id, reviewer_name, rating, `comment`, is_recommended)
VALUES ('DEMO_BOOK_02', 'Demo reader', 3, 'First impression', FALSE);
SET @review_id = LAST_INSERT_ID();

SAVEPOINT original_rating;
UPDATE Reviews SET rating = 5, is_recommended = TRUE
WHERE review_id = @review_id AND revision = 1;
SELECT review_id, rating, revision FROM Reviews WHERE review_id = @review_id;

ROLLBACK TO SAVEPOINT original_rating;
SELECT review_id, rating, revision FROM Reviews WHERE review_id = @review_id;
ROLLBACK;
SELECT COUNT(*) AS remaining_test_rows FROM Reviews WHERE review_id = @review_id;
