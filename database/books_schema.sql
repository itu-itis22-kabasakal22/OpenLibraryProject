USE openlibrary_db;

-- One row per Open Library work. ISBNs and publishers belong to editions.
-- Store the ID without the /works/ prefix, as used by BookCategories.
CREATE TABLE Books (
    book_id VARCHAR(32) PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    subtitle VARCHAR(500),
    description TEXT,
    first_publish_year SMALLINT,
    first_sentence TEXT,
    cover_id INT UNSIGNED,

    CONSTRAINT chk_books_id CHECK (CHAR_LENGTH(TRIM(book_id)) > 0),
    CONSTRAINT chk_books_title CHECK (CHAR_LENGTH(TRIM(title)) > 0),
    INDEX idx_books_title (title)
);
