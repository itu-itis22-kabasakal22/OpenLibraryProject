-- File owner: Arda Kabasakal
USE openlibrary_db;

-- Run only after the Books table has been created.
-- Existing book-category links must reference valid books.

ALTER TABLE BookCategories
ADD CONSTRAINT fk_bookcategories_book
FOREIGN KEY (book_id)
REFERENCES Books(book_id);
