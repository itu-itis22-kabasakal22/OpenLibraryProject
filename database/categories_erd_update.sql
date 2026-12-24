-- File owner: Arda Kabasakal
USE openlibrary_db;

ALTER TABLE Categories
ADD COLUMN age_group VARCHAR(50),
ADD COLUMN is_fiction BOOLEAN,
ADD COLUMN shelf_code VARCHAR(30);


ALTER TABLE Categories
RENAME COLUMN category_name TO name;
