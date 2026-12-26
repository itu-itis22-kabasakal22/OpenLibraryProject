-- File owner: Arda Kabasakal
-- CEN317E Weeks 6–7: MySQL VIEW, stored procedure and trigger.
-- Apply only after creating the existing Categories / Books / BookCategories tables.
-- This script does not drop or recreate user data tables.
USE openlibrary_db;

CREATE OR REPLACE VIEW AllBookCategories AS
SELECT book_id, primary_category_id AS category_id
FROM Books WHERE primary_category_id IS NOT NULL
UNION
SELECT book_id, category_id FROM BookCategories;

-- Week 6: virtual table for reusable aggregate reports
CREATE OR REPLACE VIEW CategoryBookCounts AS
SELECT c.category_id, c.name,
       COUNT(bc.book_id) AS book_count
FROM Categories AS c
LEFT JOIN AllBookCategories AS bc ON bc.category_id = c.category_id
GROUP BY c.category_id, c.name;

-- Usage: SELECT * FROM CategoryBookCounts;

-- Week 7: parameterized stored procedure and conditional filtering
DROP PROCEDURE IF EXISTS GetCategoryBookCounts;
DELIMITER $$
CREATE PROCEDURE GetCategoryBookCounts(IN requested_category_id INT)
BEGIN
    SELECT category_id, name, book_count
    FROM CategoryBookCounts
    WHERE requested_category_id IS NULL OR category_id = requested_category_id
    ORDER BY name;
END $$
DELIMITER ;

-- Usage: CALL GetCategoryBookCounts(NULL);
-- Usage: CALL GetCategoryBookCounts(1);

-- Week 7: trigger rejects empty book IDs before insert
DROP TRIGGER IF EXISTS ValidateBookCategoryId;
DELIMITER $$
CREATE TRIGGER ValidateBookCategoryId
BEFORE INSERT ON BookCategories
FOR EACH ROW
BEGIN
    IF CHAR_LENGTH(TRIM(NEW.book_id)) = 0 THEN
        SIGNAL SQLSTATE '45000'
          SET MESSAGE_TEXT = 'book_id cannot be blank';
    END IF;
END $$
DELIMITER ;
