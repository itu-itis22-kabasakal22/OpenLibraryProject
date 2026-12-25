-- Original Books-module contributor: @itu-itis24-zeytin24 (full display name needs confirmation).
-- Required before database/schema_bora.sql because Editions references Books.
-- Run Categories first so the primary_category_id foreign key can be created.

USE openlibrary_db;

CREATE TABLE IF NOT EXISTS Books (
    book_id VARCHAR(32) NOT NULL,
    primary_category_id INT NULL,
    title VARCHAR(500) NOT NULL,
    description VARCHAR(2000) NULL,
    publish_year INT NULL,
    language VARCHAR(50) NULL,
    cover_url VARCHAR(500) NULL,
    PRIMARY KEY (book_id),
    CONSTRAINT fk_books_primary_category
        FOREIGN KEY (primary_category_id)
        REFERENCES Categories(category_id)
        ON DELETE SET NULL,
    CONSTRAINT chk_books_id CHECK (CHAR_LENGTH(TRIM(book_id)) > 0),
    CONSTRAINT chk_books_title CHECK (CHAR_LENGTH(TRIM(title)) > 0),
    INDEX idx_books_title (title)
);
