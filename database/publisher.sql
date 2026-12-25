-- Owner: Bora Bayram (820220318)
-- Optional sample data. Create the tables first with schema_bora.sql.
-- INSERT IGNORE depends on the unique publisher name constraint.

USE openlibrary_db;

INSERT IGNORE INTO publishers
    (name, country, city, website, description, founded_year)
VALUES
    ('Penguin Random House', 'USA', 'New York',
     'https://www.penguinrandomhouse.com',
     'International publishing company', 1927),
    ('HarperCollins', 'USA', 'New York',
     'https://www.harpercollins.com',
     'International book publisher', 1989),
    ('Can Yayinlari', 'Turkey', 'Istanbul',
     'https://www.canyayinlari.com',
     'Turkish publishing house', 1981);

SELECT * FROM publishers ORDER BY publisher_id;
