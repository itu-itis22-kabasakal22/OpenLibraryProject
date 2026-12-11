-- Reviews modülü: kitap yorumları

-- 1. Bütün yorumları listele
SELECT *
FROM Reviews
ORDER BY review_id DESC;

-- 2. Belirli bir kitabın yorumları
SELECT
    review_id,
    reviewer_name,
    rating,
    review_title,
    review_text
FROM Reviews
WHERE book_id = 'OL12345W'
ORDER BY rating DESC;

-- 3. Kitapların yorum istatistikleri
SELECT
    book_id,
    COUNT(*) AS review_count,
    ROUND(AVG(rating), 2) AS average_rating
FROM Reviews
GROUP BY book_id
ORDER BY average_rating DESC;