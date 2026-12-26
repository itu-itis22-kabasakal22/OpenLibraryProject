-- Mehmet Zeytin - 820240722
USE openlibrary_db;

CREATE TABLE Books (
    book_id VARCHAR(32) PRIMARY KEY,
    primary_category_id INT,
    title VARCHAR(500) NOT NULL,
    description VARCHAR(2000),
    publish_year INT,
    language VARCHAR(50),
    cover_url VARCHAR(500),

    CONSTRAINT fk_books_primary_category FOREIGN KEY (primary_category_id)
        REFERENCES Categories(category_id) ON DELETE SET NULL,
    CONSTRAINT chk_books_id CHECK (CHAR_LENGTH(TRIM(book_id)) > 0),
    CONSTRAINT chk_books_title CHECK (CHAR_LENGTH(TRIM(title)) > 0),
    INDEX idx_books_title (title)
);
