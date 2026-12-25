-- Original Books-module contributor: @itu-itis24-zeytin24 (full display name needs confirmation).
-- Optional demo rows. Run only after Books and Categories schemas.

USE openlibrary_db;

INSERT IGNORE INTO Books (book_id, title, description, publish_year, language)
VALUES
    ('DEMO_BOOK_01', 'The Silent Island', 'A mystery on a remote island.', 2018, 'English'),
    ('DEMO_BOOK_02', 'Kayıp Harita', 'Eski bir haritanın izinde bir yolculuk.', 2021, 'Türkçe'),
    ('DEMO_BOOK_03', 'The Last Train', 'Two strangers meet on a night train.', 2023, 'English');
