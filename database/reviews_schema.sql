-- Run once on MySQL 8.0.16+ (enforced CHECK constraints).
-- After Books is available, run reviews_book_fk.sql before loading reviews.
USE openlibrary_db;

CREATE TABLE Reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id VARCHAR(32) NOT NULL,
    reviewer_name VARCHAR(100) NOT NULL,
    rating TINYINT NOT NULL,
    review_title VARCHAR(200),
    review_text TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_reviews_book CHECK (CHAR_LENGTH(TRIM(book_id)) > 0),
    CONSTRAINT chk_reviews_name CHECK (CHAR_LENGTH(TRIM(reviewer_name)) > 0),
    CONSTRAINT chk_reviews_rating CHECK (rating BETWEEN 1 AND 5),
    INDEX idx_reviews_book_rating (book_id, rating, review_id)
) ENGINE = InnoDB;
