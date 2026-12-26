-- Arda Uruş | 820230318 | Reviews
-- Fresh MySQL 8.0.16+ installations only. See reviews_migrate.sql for upgrades.
USE openlibrary_db;

CREATE TABLE Reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id VARCHAR(32) NOT NULL,
    reviewer_name VARCHAR(100) NOT NULL,
    rating INT NOT NULL,
    review_title VARCHAR(200),
    `comment` TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    review_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    is_recommended BOOLEAN,
    revision INT UNSIGNED NOT NULL DEFAULT 1,

    CONSTRAINT chk_reviews_book CHECK (CHAR_LENGTH(TRIM(book_id)) > 0),
    CONSTRAINT chk_reviews_name CHECK (CHAR_LENGTH(TRIM(reviewer_name)) > 0),
    CONSTRAINT chk_reviews_rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT chk_reviews_recommended CHECK (is_recommended IN (0, 1)),
    INDEX idx_reviews_book_rating (book_id, rating, review_id)
) ENGINE = InnoDB;

-- A form opened before another write must not overwrite that newer revision.
CREATE TRIGGER reviews_bump_revision
BEFORE UPDATE ON Reviews FOR EACH ROW
SET NEW.revision = OLD.revision + 1;
