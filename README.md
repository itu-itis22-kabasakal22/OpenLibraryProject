<!-- Integration maintainer: Bora Bayram (820220318) -->
# OpenLibraryProject

CEN317E Database Systems, Fall 2026. This integration branch combines Books,
Categories, Publishers, Editions and Reviews in one Flask application.

## Technology

- Python 3.10+, Flask
- MySQL 8.x, mysql-connector-python (parameterized SQL; no ORM)
- Open Library public API for importing Works and Editions

## Fresh database setup

Run these scripts in this order on a **fresh** database. Back up any existing
database before changing its schema.

1. Create the database if it does not exist:

   ```sql
   CREATE DATABASE IF NOT EXISTS openlibrary_db;
   ```

2. Create Categories and BookCategories:

   ```bash
   mysql -u root -p openlibrary_db < database/schema.sql
   ```

3. Create Books (it references Categories):

   ```bash
   mysql -u root -p openlibrary_db < database/books_schema.sql
   ```

4. Link books to categories, create the remaining tables and install category views.
   Use the following scripts for a fresh installation only. For an existing Reviews
   table, check the migration instructions below.

   ```bash
   mysql -u root -p openlibrary_db < database/bookcategories_books_fk.sql
   mysql -u root -p openlibrary_db < database/schema_bora.sql
   mysql -u root -p openlibrary_db < database/reviews_schema.sql
   mysql -u root -p openlibrary_db < database/reviews_book_fk.sql
   mysql -u root -p openlibrary_db < database/categories_advanced.sql
   ```

5. Optional demo rows:

   ```bash
   mysql -u root -p openlibrary_db < database/books_sample.sql
   mysql -u root -p openlibrary_db < database/publisher.sql
   ```

Do not run `database/categories_work.sql` in addition to `database/schema.sql`
on the same fresh database; both create Categories. The category endpoints require the views in
`database/categories_advanced.sql`. The `AllBookCategories` view combines primary
and additional assignments using UNION, so each book counts once per category.
Edit the primary category in Books. Removing an extra link in Categories leaves
the primary assignment unchanged.

### Existing database migration

**Reviews (Arda Uruş, 820230318).** The original `review_text` schema keeps
its existing web forms. No database change runs when the app starts.
To enable the new forms, filters and revision checks on that schema, back up
MySQL, stop the app, select the target database in your SQL client and run
[`database/reviews_migrate.sql`](database/reviews_migrate.sql) **once**.
Skip this step on a fresh installation or on an already upgraded table.
See the [Reviews setup and verification guide](docs/reviews.md) for checks,
the optional rating procedure and an isolated local demo.

The new `database/schema_bora.sql` uses `CREATE TABLE IF NOT EXISTS`; it does
not modify older tables that already exist. If your database has the earlier
Publishers / Editions layout, back it up and review
`database/migrate_publishers_editions.sql` before running it. That migration is
for the legacy schema only. Do not run it after creating the new schema.

## Environment and startup

1. Copy `.env.example` to `.env`.
2. Set your own `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`,
   `DB_NAME` and a random `FLASK_SECRET_KEY`. Do not commit `.env`.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements-dev.txt
   ```

4. Import a starter set of Books from Open Library, then import their Editions
   and Publisher names:

   ```bash
   python importbook.py
   python import_data.py
   ```

5. Start the application:

   ```bash
   python app.py
   ```

Open `http://127.0.0.1:5000/`.

## Browser pages

| Page | URL | Features |
|---|---|---|
| Home | `/` | Navigation |
| Books | `/books` | Search, filter, view, create, edit and delete |
| Categories | `/categories/ui` | Manage categories and book links |
| Reviews | `/reviews` | Browse, add, edit and delete reviews |
| Publishers | `/publishers` | Search, create, list, edit and delete |
| Editions | `/editions` | Search, create, list, edit and delete |

The Editions list joins Books and Publishers to show their names. A Publisher
may be left blank for an Edition. Deleting a Publisher sets the related
`Editions.publisher_id` values to NULL. Deleting a Book referenced by Editions
is restricted by the foreign key.

## Categories JSON API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/categories?q=Science` | List and search |
| POST | `/categories` | Create |
| GET | `/categories/1` | Read one |
| PUT | `/categories/1` | Update |
| DELETE | `/categories/1` | Delete |
| GET | `/categories/1/books` | List linked book IDs |
| POST | `/categories/1/books` | Link a book |
| DELETE | `/categories/1/books/OL123W` | Remove a link |
| GET | `/categories/stats` | Book counts by category |
| GET | `/categories/unused` | Categories with no book links |

## Tests

Run the tests with the following command. MySQL review tests are skipped unless
`REVIEWS_TEST_BOOK_ID` identifies an existing book in an isolated test database.

```bash
python -m pytest tests -q
```

A separate integration test against the group's actual MySQL database is still
required before marking every CRUD and foreign-key item as Done in the
project-evaluation form.

### MySQL foreign-key smoke test

After creating all four related tables, run
`tests/publishers_editions_fk_smoke.sql` in MySQL Workbench. It creates temporary
Books, Publisher and Edition rows, checks the JOIN output and confirms that
deleting a Publisher sets `Editions.publisher_id` to NULL. The script rolls
back its transaction. The Book `ON DELETE RESTRICT` check is documented as a
separate statement in the script because it is expected to raise MySQL error
1451; run that statement before removing the temporary Edition.
