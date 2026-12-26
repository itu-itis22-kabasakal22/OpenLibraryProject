<!-- Arda Uruş | 820230318 | Reviews -->
# Reviews

Arda Uruş · 820230318 · Member 3 · `feature/reviews-arda`

## Run the isolated demo on Windows

Start local MySQL 8.0.16+ and open a full Git clone on this branch. Run
these commands from the repository root in PowerShell with Python 3.10+.

```powershell
git fetch origin feature/books-mehmet
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe reviews_demo.py
```

Open [Reader reviews](http://127.0.0.1:5000/reviews). The launcher asks
for your local MySQL password if DB_PASSWORD is unset. It uses DB_USER
(default root), DB_PORT (default 3306) and 127.0.0.1. It creates a separate
`openlibrary_reviews_demo` database, requiring database, table, trigger
and routine privileges on first launch. It never runs the migration.
An existing demo is reused as-is. After an interrupted installation,
check the demo schema before continuing.

The demo reads the Books schema and the three sample books from the exact Git
objects in Mehmet Zeytin's commit `d6fb600`. It adds three fictional reviews
once. It does not check out another branch. The normal app uses no Git commands.

## Use an existing project installation

1. Back up the database first. MySQL DDL can implicitly commit. The Git
   backup covers source code only. Check the database selected by each SQL file.
2. For `openlibrary_db`, install Categories and the team's Books table first.
   Match the character set and collation of `Books.book_id VARCHAR(32)`.
3. Choose one path. On a **new** installation run
   [reviews_schema.sql](../database/reviews_schema.sql). On a copy of the
   **23 December schema** from `3df5c83` run
   [reviews_migrate.sql](../database/reviews_migrate.sql) once. The migration
   preserves IDs, titles and timestamps, renames review_text to comment,
   derives the review date from created_at and leaves past recommendations unknown.
4. Check for unmatched books with query 4 in
   [reviews_queries.sql](../database/reviews_queries.sql). Resolve any missing
   parents. Check `SHOW CREATE TABLE Reviews` and run
   [reviews_book_fk.sql](../database/reviews_book_fk.sql) once if the FK is absent.
5. Optionally install [reviews_report.sql](../database/reviews_report.sql)
   once. Run `CALL review_rating_distribution('DEMO_BOOK_02');` to show the
   five rating counts, including zeroes. Use an existing ID in other datasets.
6. Configure DB_HOST, DB_PORT, DB_USER, DB_PASSWORD and DB_NAME in the process
   environment. Set a random FLASK_SECRET_KEY shared by workers for persistent
   sessions. The standalone default rotates on restart. Run `python app.py`
   and go to `/reviews`. The existing Categories API and root route stay intact.

## Demonstration

- Open `/reviews?book_id=DEMO_BOOK_02` for **Kayıp Harita**. Search comments,
  reviewer names and titles or check Recommended only. The count and mean
  cover the entire filtered selection. Each page shows at most 10 reviews.
- Write a review. Choose exactly one of 1–5 stars, a book, reviewer name
  and date. The title and comment are optional. Edit a score and confirm
  deletion separately. Only POST writes. A signed Flask session supplies
  a CSRF token and confirmation messages. The module has no user accounts.
- Open the same edit form twice. Save one tab and then the other. The
  `reviews_bump_revision` trigger increments revision before every update.
  The second write affects no rows and returns HTTP 409. Delete uses the
  same version check. Validation errors cause rollback.
- Run [reviews_transaction.sql](../tests/reviews_transaction.sql) in a
  separate test connection with the sample book present. SAVEPOINT restores
  both rating and revision, then the full rollback removes the trial review.
  An auto-increment gap is normal.

## Data model and queries

One book has zero or more reviews. Each review references one existing
book. ON DELETE RESTRICT prevents deletion of a reviewed book. The five
non-key fields in the diagram are reviewer_name, rating, comment,
review_date and is_recommended. The schema also retains review_title and
created_at and adds a technical revision counter.

The only assumed candidate key is review_id. It determines every review
attribute. Names may repeat and one reader may review a book more than once.
Values are atomic and no proper subset of the key determines a non-key field.
The dependency book_id → book title belongs in Books. Reading the title with
a JOIN avoids a transitive dependency in Reviews. Under these assumptions
Reviews satisfies 3NF. Query 1 lists the joined rows. Query 3 uses LEFT JOIN
to retain books with zero reviews.

The Python helpers in [reviews.py](../reviews.py) accept a dictionary cursor.
They keep the original review_text API as an alias for the comment column.
The caller controls commit and rollback. All user values use bound SQL
parameters with mysql-connector-python. The Flask forms use HTML, custom CSS
and standard Flask sessions. No JavaScript, ORM, file uploads or BLOBs are used.

## Tests

With the same Python environment and local credentials, run the following
against a **test** database. Set DB_PASSWORD in your process if required.
Without REVIEWS_TEST_BOOK_ID the three database tests are skipped.

```powershell
$env:DB_NAME = "openlibrary_reviews_demo"
$env:REVIEWS_TEST_BOOK_ID = "DEMO_BOOK_02"
.\.venv\Scripts\python.exe -m pytest tests -q
```

The MySQL tests roll back their changes. They check CRUD, the book title,
FK error 1452, rating constraints, pagination, literal wildcard searches,
recommendations and stale writes. Flask tests check CSRF and reject duplicate,
missing, non-integer and out-of-range ratings before any write.

## Team integration note

The team snapshot `integration/team-mehmet` at `fbcdecc` already registers
a separate blueprint named reviews. Keep **one** registration. In a test copy
of the combined app, keep its own connection factory, secret and Books module.
Replace the import of reviews_bp with `from reviews_web import create_reviews_blueprint`
and its registration with `app.register_blueprint(create_reviews_blueprint(connect))`.
Keep reviews_enabled so Books can link to reviews.index. Include this branch's
Reviews Python, SQL, templates/reviews and static/reviews files together.

The old team's form test targets /add, /update and a review_text SQL column.
Port it to /reviews/new, /reviews/<id>/edit and /reviews/<id>/delete with
the CSRF token and current revision before merging. This version uses
HTTP 303 after a write and the physical column is now comment.
