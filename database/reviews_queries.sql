-- Arda Uruş | 820230318 | Reviews
-- Run in the selected schema. Check SELECT DATABASE() first.

-- 1. Resolve book titles at read time. The title stays in Books.
SELECT r.review_id, b.title AS book_title, r.reviewer_name, r.rating,
       r.`comment`, r.review_date, r.is_recommended
FROM Reviews AS r
JOIN Books AS b ON b.book_id = r.book_id
ORDER BY r.review_date DESC, r.review_id DESC;

-- 2. Reviews of one book from the Books module's sample data.
SET @book_id = 'DEMO_BOOK_02';
SELECT b.title, r.reviewer_name, r.rating, r.review_title, r.`comment`
FROM Reviews AS r
JOIN Books AS b ON b.book_id = r.book_id
WHERE r.book_id = @book_id
ORDER BY r.rating DESC, r.review_id DESC;

-- 3. Include books with zero reviews. A missing rating has no average.
SELECT b.book_id, b.title, COUNT(r.review_id) AS review_count,
       ROUND(AVG(r.rating), 2) AS average_rating,
       COUNT(CASE WHEN r.is_recommended = 1 THEN 1 END) AS recommendations
FROM Books AS b
LEFT JOIN Reviews AS r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
ORDER BY average_rating DESC, b.book_id;

-- 4. Check for orphan reviews before installing reviews_book_fk.sql.
SELECT r.review_id, r.book_id
FROM Reviews AS r
LEFT JOIN Books AS b ON b.book_id = r.book_id
WHERE b.book_id IS NULL;
