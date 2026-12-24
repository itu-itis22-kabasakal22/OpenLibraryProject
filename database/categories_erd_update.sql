USE openlibrary_db;

ALTER TABLE Categories
ADD COLUMN age_group VARCHAR(50),
ADD COLUMN is_fiction BOOLEAN,
ADD COLUMN shelf_code VARCHAR(30);
