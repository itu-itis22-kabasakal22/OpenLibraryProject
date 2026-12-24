-- File owner: Arda Kabasakal
-- Run after creating the Categories table.
USE openlibrary_db;

DESCRIBE Categories;

-- INSERT
INSERT INTO Categories
(name, description, age_group, is_fiction, shelf_code)
VALUES
('Psychology', 'Books about human behaviour',
 'Adult', FALSE, 'PSY'),

('Neuroscience', 'Books about the brain',
 'Adult', FALSE, 'NEU'),

('Computer Science', 'Books about computing',
 'Adult', FALSE, 'CS'),

('History', 'Books about historical events',
 'All Ages', FALSE, 'HIS');

-- UPDATE
UPDATE Categories
SET description = 'Psychology and human behaviour books'
WHERE name = 'Psychology';

-- DELETE example
INSERT INTO Categories (name)
VALUES ('test_category');

DELETE FROM Categories
WHERE name = 'test_category';

-- SELECT
SELECT * FROM Categories;

