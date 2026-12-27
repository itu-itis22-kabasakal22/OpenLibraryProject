-- Arda Uruş | 820230318 | Reviews
-- Run once after both Books and Reviews exist. Existing book IDs must match.
USE openlibrary_db;

ALTER TABLE Reviews
    ADD CONSTRAINT fk_reviews_book FOREIGN KEY (book_id)
    REFERENCES Books(book_id) ON DELETE RESTRICT;
