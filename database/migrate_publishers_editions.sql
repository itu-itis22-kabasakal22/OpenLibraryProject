-- Owner: Bora Bayram (820220318)
-- One-time migration from the older database/schema_bora.sql.
-- Run only if Publishers and Editions were created with the OLD schema:
--   Publishers: publisher_id, name, country, city, founded_year
--   Editions: edition_id, book_id, publisher_id, isbn, publish_date,
--             page_count, language
--
-- Back up the database before running this script.
-- If you already created the tables with the NEW schema_bora.sql,
-- do not run this migration.
--
-- Check for duplicate publisher names first. The final UNIQUE index will fail
-- if duplicates exist; merge those rows and update Editions.publisher_id
-- references before continuing:
-- SELECT name, COUNT(*) FROM publishers GROUP BY name HAVING COUNT(*) > 1;

USE openlibrary_db;

ALTER TABLE publishers
    ADD COLUMN website VARCHAR(500) NULL,
    ADD COLUMN description TEXT NULL,
    ADD CONSTRAINT uq_publishers_name UNIQUE (name);

ALTER TABLE editions
    ADD COLUMN title VARCHAR(500) NULL AFTER publisher_id,
    ADD COLUMN publish_year SMALLINT UNSIGNED NULL AFTER title,
    ADD COLUMN format VARCHAR(100) NULL AFTER language;

-- The old schema stored the publication date but not the edition title.
-- Use the related book title as a safe initial value; it can be edited later.
UPDATE editions AS e
INNER JOIN Books AS b ON b.book_id = e.book_id
SET e.title = b.title
WHERE e.title IS NULL;

UPDATE editions
SET publish_year = YEAR(publish_date)
WHERE publish_year IS NULL
  AND publish_date IS NOT NULL
  AND YEAR(publish_date) BETWEEN 1000 AND 9999;

ALTER TABLE editions
    MODIFY COLUMN title VARCHAR(500) NOT NULL;
