-- Arda Uruş | 820230318 | Reviews
-- One-time upgrade from the review_text schema (3df5c83 or main 43b34f9).
-- Back up MySQL first. Run during a maintenance window with the app stopped.
-- Keeps IDs, titles, timestamps, the rating constraint and any existing FK.
-- Select the intended schema explicitly in your MySQL client before running
-- this file. Do not switch databases here or change other modules.

ALTER TABLE Reviews
    RENAME COLUMN review_text TO `comment`,
    MODIFY COLUMN rating INT NOT NULL,
    ADD COLUMN review_date DATE NULL,
    ADD COLUMN is_recommended BOOLEAN,
    ADD COLUMN revision INT UNSIGNED NOT NULL DEFAULT 1,
    ADD CONSTRAINT chk_reviews_recommended CHECK (is_recommended IN (0, 1));

-- No historical recommendation can be inferred from a numeric rating.
UPDATE Reviews SET review_date = DATE(created_at) WHERE review_date IS NULL;
ALTER TABLE Reviews MODIFY COLUMN review_date DATE NOT NULL DEFAULT (CURRENT_DATE);

CREATE TRIGGER reviews_bump_revision
BEFORE UPDATE ON Reviews FOR EACH ROW
SET NEW.revision = OLD.revision + 1;
