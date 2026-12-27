-- Arda Uruş | 820230318 | Reviews
-- Optional. Install once after Books and Reviews are available.
-- Run in the selected schema. Check SELECT DATABASE() first.

-- Show the distribution, including zero counts, for one book.
CREATE PROCEDURE review_rating_distribution(IN p_book_id VARCHAR(32))
    SELECT scores.rating, COUNT(r.review_id) AS review_count
    FROM (SELECT 5 AS rating UNION ALL SELECT 4 UNION ALL SELECT 3
          UNION ALL SELECT 2 UNION ALL SELECT 1) AS scores
    LEFT JOIN Reviews AS r
        ON r.rating = scores.rating AND r.book_id = p_book_id
    GROUP BY scores.rating
    ORDER BY scores.rating DESC;

CALL review_rating_distribution('DEMO_BOOK_02');
