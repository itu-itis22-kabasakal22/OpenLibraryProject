# OpenLibraryProject — Categories module

CEN317E Database Systems, Fall 2026. This module implements the team's
**Categories / BookCategories** responsibility using the existing MySQL tables.
The team's Books, Authors, Editions, Publishers and Reviews modules are separate.

## Technology

- Python 3.10+, Flask
- MySQL 8.x and mysql-connector-python (parameterized SQL, no ORM)

## Setup

1. Create a local database and initialize tables from the **existing** script:

   ```sql
   CREATE DATABASE IF NOT EXISTS openlibrary_db;
   ```

   ```bash
   mysql -u root -p < database/schema.sql
   ```

   Run schema.sql **only on a fresh database**; it has CREATE TABLE statements
   without IF NOT EXISTS. The existing categories_work.sql also creates tables
   and inserts sample data, so do not run both scripts against the same tables.

2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` in
   the environment (see .env.example; do not commit secrets).
4. Start the development server: `python app.py`.
5. Try `http://127.0.0.1:5000/categories`.

Example create:
```bash
curl -X POST http://127.0.0.1:5000/categories \
  -H 'Content-Type: application/json' \
  -d '{"category_name":"Physics","description":"Physics books"}'
```

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /categories | List all, optional `?q=Science` filter |
| POST | /categories | Create (`category_name`, `description`) |
| GET | /categories/1 | Get one |
| PUT | /categories/1 | Edit one |
| DELETE | /categories/1 | Delete one with no linked books |
| GET | /categories/1/books | List linked book IDs |
| POST | /categories/1/books | Link a book ID |
| DELETE | /categories/1/books/OL123W | Remove a link |
| GET | /categories/stats | Book counts by category |
| GET | /categories/unused | Categories with no book links |

## Course topics demonstrated (weeks 1–7)

| Week | Project feature / location |
|---|---|
| 1 | Database application architecture: Flask ↔ MySQL |
| 2 | Relational model, PK/FK/composite key: database/schema.sql |
| 3 | DDL, INSERT/UPDATE/DELETE, constraints: existing scripts and app.py |
| 4 | SELECT, JOIN, subqueries, IN, EXISTS, CTE: database/categories_queries.sql |
| 5 | COUNT, GROUP BY, HAVING, LEFT JOIN: database/categories_queries.sql |
| 6 | VIEW and Python database access with execute/fetch/commit: app.py, database/categories_advanced.sql |
| 7 | MySQL stored procedure and trigger: database/categories_advanced.sql |

See `docs/category_design.md` for the relational design and current integration
limitations. Advanced SQL objects are **optional**; to install them after
creating the tables:

```bash
mysql -u root -p < database/categories_advanced.sql
```

## Notes

- Existing `database/schema.sql` and `database/categories_work.sql` are
  intentionally unchanged.
- The team has not yet provided a Books table schema. Consequently
  `BookCategories.book_id` is a VARCHAR(32) without a Books foreign key;
  the API returns book IDs rather than full book records.
- Linked books block category deletion under the existing FK; unlink first.
- Python smoke tests use mocked DB calls: `pip install -r requirements-dev.txt`,
  then `python -m pytest tests -q`.
- Integration against a running local MySQL database is still required.
