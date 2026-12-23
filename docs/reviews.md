# Reviews

## MySQL setup

1. Use a local MySQL 8.0.16+ database named `openlibrary_db`. Run
   `database/reviews_schema.sql` once to create the Reviews table.
2. Once the Books module is installed, run `database/reviews_book_fk.sql`
   once. Both tables use `book_id VARCHAR(32)` with the same database defaults.
   Until this step, the database cannot check whether a book exists. Resolve
   any unmatched book IDs before adding the constraint. The constraint blocks
   deletion of books that still have reviews.
3. Run `database/reviews_queries.sql` to list reviews and see average ratings.
   Replace `OL12345W` in the second query with a book ID from your test data.

## Python example

Use the same `DB_*` environment variables as the Categories app. The caller
controls the transaction. This example assumes that book `OL12345W` exists.

```python
from app import connect
from reviews import create_review, list_reviews

with connect() as db, db.cursor(dictionary=True) as cursor:
    review_id = create_review(cursor, "OL12345W", "Ada", 5, "Great read")
    print(list_reviews(cursor, "OL12345W"))
    db.commit()
```

`get_review(cursor, review_id)` returns a row or `None`. Pass all three
keyword arguments to `update_review` (`rating`, `review_title`, `review_text`).
Use `None` to clear either text field. `delete_review` returns a boolean.

## Tests

Install `requirements-dev.txt` and run `python -m pytest tests -q`.
For the MySQL test, point the app at a local test database with Reviews
installed and set an existing book ID in PowerShell. The test rolls back
its transaction even if an assertion fails.

```powershell
$env:REVIEWS_TEST_BOOK_ID = "OL12345W"
python -m pytest tests/test_reviews.py -q
```
