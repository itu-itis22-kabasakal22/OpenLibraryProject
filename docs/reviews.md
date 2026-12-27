<!-- Arda Uruş | 820230318 | Reviews -->
# Reviews

Arda Uruş · 820230318 · Member 3

## Run the isolated demo on Windows

Start local MySQL 8.0.16+ and open the integrated project folder. Run
these commands from the repository root in PowerShell with Python 3.10+.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe reviews_demo.py
```

Open [Reader reviews](http://127.0.0.1:5000/reviews). The launcher asks
for your local MySQL password if DB_PASSWORD is unset. It uses DB_USER
(default root), DB_PORT (default 3306) and 127.0.0.1. It creates a separate
`openlibrary_team_reviews_demo` database, requiring database, table, trigger
and routine privileges on first launch. It never runs the migration.
An existing demo is reused as-is. After an interrupted installation,
check the demo schema before continuing.

The demo uses the team SQL scripts and three sample books. It adds three
fictional reviews once. No Git checkout or network download is required.

## Which version opens at /reviews?

Check the actual database used by Flask. The example below assumes the
default project database. Change it if your team uses another name.

```sql
USE openlibrary_db;
SELECT DATABASE();
SHOW CREATE TABLE Reviews;
SELECT COUNT(*) FROM Reviews;
```

- **No Reviews table** — follow the [fresh installation](../README.md) in order.
- **review_text and no revision** — the original web screens continue to
  work. To enable the upgraded screens, back up the database, stop writes,
  confirm the selected schema and run
  [reviews_migrate.sql](../database/reviews_migrate.sql) once in that session.
  It renames review_text to comment and retains IDs, titles and timestamps.
  Existing dates come from created_at. Unknown recommendations remain NULL.
- **comment, review_date, is_recommended and revision** — the new pages are
  enabled. Skip the migration. Verify that the trigger is installed using
  `SHOW TRIGGERS LIKE 'Reviews';` and that the row count is unchanged.

For any other layout, compare the schema with
[reviews_schema.sql](../database/reviews_schema.sql) before making changes.
MySQL DDL can implicitly commit. Keep the database backup for rollback
together with the matching code revision. Switching Git revisions alone
does not restore a migrated database. No request runs DDL.

## Full app setup

1. The project SQL scripts generally select openlibrary_db. Confirm the
   target before running them. The migration uses the current database.
   Select that same schema for the queries, procedure and transaction example.
2. The Books and Reviews identifiers are VARCHAR(32) and must agree in
   character set and collation. Check for unmatched books with query 4 in
   [reviews_queries.sql](../database/reviews_queries.sql). Resolve missing
   parents and apply [reviews_book_fk.sql](../database/reviews_book_fk.sql)
   only if fk_reviews_book is absent.
3. Optionally install [reviews_report.sql](../database/reviews_report.sql)
   once. Run `CALL review_rating_distribution('DEMO_BOOK_02');` for all five
   rating counts, including zeroes. Use an existing ID in other datasets.
4. Use the team environment variables listed in the README. Configure a
   random FLASK_SECRET_KEY shared by workers for persistent sessions.
   The development fallback rotates on restart. Run `python app.py` and
   visit `/reviews` or open a book's detail page.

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

The upgraded [reviews.py](../reviews.py) helpers accept a dictionary cursor.
The original web forms use [reviews_legacy.py](../reviews_legacy.py).
They keep the original review_text API as an alias for the comment column.
The caller controls commit and rollback. All user values use bound SQL
parameters with mysql-connector-python. The Flask forms use HTML, custom CSS
and standard Flask sessions. The updated screens require no JavaScript. The original forms use modal dialogs. No ORM, file uploads or BLOBs are used.

## Tests

With the same Python environment and local credentials, run the following
against a **test** database. Set DB_PASSWORD in your process if required.
Without REVIEWS_TEST_BOOK_ID the live database tests are skipped.

```powershell
$env:DB_NAME = "openlibrary_team_reviews_demo"
$env:REVIEWS_TEST_BOOK_ID = "DEMO_BOOK_02"
.\.venv\Scripts\python.exe -m pytest tests -q
```

SQL helper tests use rollback. Form tests commit and clean up their own trial rows. They check CRUD, the book title,
FK error 1452, rating constraints, pagination, literal wildcard searches,
recommendations and stale writes. Flask tests check CSRF and reject duplicate,
missing, non-integer and out-of-range ratings before any write.
