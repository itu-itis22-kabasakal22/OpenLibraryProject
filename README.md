<!-- File owner: Arda Kabasakal -->

# OpenLibraryProject — Categories Module

CEN317E Database Systems — Fall 2026

This project implements the Categories and BookCategories modules of the OpenLibrary database.

The database design is based on the team's Entity-Relationship (ER) diagram.

The project uses Python, Flask, and MySQL to demonstrate database design, SQL queries, CRUD operations, and database application development.

## 1. Technologies

- Python 3.10+
- Flask
- MySQL 8.x
- mysql-connector-python
- SQL
- Git and GitHub

SQL queries use parameterized statements to help prevent SQL injection. No ORM is used.

## 2. Database Design

### Categories Table

The Categories table stores information about book categories.

| Column | Data Type | Description |
|---|---|---|
| category_id | INT | Primary Key, AUTO_INCREMENT |
| name | VARCHAR(100) | Category name, UNIQUE, NOT NULL |
| description | VARCHAR(255) | Category description |
| age_group | VARCHAR(50) | Target age group |
| is_fiction | BOOLEAN | Fiction classification |
| shelf_code | VARCHAR(30) | Category shelf code |

### BookCategories Table

The BookCategories table represents the many-to-many relationship between books and categories.

| Column | Data Type | Description |
|---|---|---|
| book_id | VARCHAR(32) | Book identifier |
| category_id | INT | Foreign Key referencing Categories |

The composite primary key is:

`PRIMARY KEY (book_id, category_id)`

This prevents assigning the same category to the same book more than once.

The category_id column references Categories(category_id).

The foreign key to the Books table will be added when the team's Books schema is finalized and integrated.

## 3. Project Structure

```text
OpenLibraryProject/
|
|-- app.py
|-- README.md
|-- requirements.txt
|-- requirements-dev.txt
|-- .env.example
|
|-- database/
|   |-- schema.sql
|   |-- categories_erd_update.sql
|   |-- categories_work.sql
|   |-- categories_queries.sql
|   |-- categories_advanced.sql
|
|-- docs/
|   |-- category_design.md
|
|-- tests/
```

### File Descriptions

- `app.py`: Flask application and category API endpoints.
- `schema.sql`: Creates the Categories and BookCategories tables.
- `categories_erd_update.sql`: Updates the previous Categories table to match the revised ER diagram.
- `categories_work.sql`: Sample category data and basic SQL operations.
- `categories_queries.sql`: SELECT, JOIN, subqueries, aggregation, CTE, and CASE examples.
- `categories_advanced.sql`: VIEW, Stored Procedure, and Trigger examples.
- `docs/category_design.md`: Database design documentation.
- `tests/`: Automated application tests.

## 4. Database Setup

### Option A — Fresh Database

Create the database in MySQL:

```sql
CREATE DATABASE IF NOT EXISTS openlibrary_db;
```

Then execute:

```bash
mysql -u root -p < database/schema.sql
```

This creates the Categories and BookCategories tables with the updated structure.

Run this script only when creating fresh tables.

### Option B — Existing Database

If the previous Categories table already exists, use the migration script:

```bash
mysql -u root -p < database/categories_erd_update.sql
```

This script:

1. Adds the `age_group` column.
2. Adds the `is_fiction` column.
3. Adds the `shelf_code` column.
4. Renames `category_name` to `name`.

The migration preserves existing category records.

Run the migration only once on the expected old schema.

Do not run both schema.sql and categories_erd_update.sql against the same existing tables.

### Sample Data

To insert example categories into a fresh database after creating the tables:

```bash
mysql -u root -p < database/categories_work.sql
```

The file demonstrates:

- INSERT
- SELECT
- UPDATE
- DELETE

Do not rerun sample inserts without checking for existing records, because category names must be unique.

## 5. Application Setup

Install the required Python packages:

```bash
python -m pip install -r requirements.txt
```

Configure the following environment variables:

```text
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=openlibrary_db
```

See `.env.example` for the configuration fields.

Set the variables in the application's environment before starting Flask. The current app.py reads them using `os.getenv()`.

Do not commit database passwords or other secrets to GitHub.

Start the Flask application:

```bash
python app.py
```

The default development server runs at:

http://127.0.0.1:5000

To list all categories, open:

http://127.0.0.1:5000/categories

## 6. REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /categories | List all categories |
| GET | /categories?q=Science | Search categories by name |
| GET | /categories/1 | Get a category by ID |
| POST | /categories | Create a category |
| PUT | /categories/1 | Update a category |
| DELETE | /categories/1 | Delete a category |
| GET | /categories/1/books | List linked book IDs |
| POST | /categories/1/books | Link a book to a category |
| DELETE | /categories/1/books/OL123W | Remove a book-category link |
| GET | /categories/stats | Show book counts by category |
| GET | /categories/unused | List categories without linked books |

### Example: Create Category

Send a POST request to:

`http://127.0.0.1:5000/categories`

Example JSON body:

```json
{
  "name": "Physics",
  "description": "Books about physics",
  "age_group": "Adult",
  "is_fiction": false,
  "shelf_code": "PHY"
}
```

The application automatically generates the category_id.

The `name` field is required.

The other fields are optional.

### Example: Update Category

Send a PUT request to:

`http://127.0.0.1:5000/categories/1`

Example JSON body:

```json
{
  "name": "Computer Science",
  "description": "Programming and computer science books",
  "age_group": "Adult",
  "is_fiction": false,
  "shelf_code": "CS"
}
```

The current PUT endpoint replaces the category's editable fields. Omitted optional fields are saved as NULL.

### Example: Link Book to Category

Send a POST request to:

`http://127.0.0.1:5000/categories/1/books`

Example JSON body:

```json
{
  "book_id": "OL123W"
}
```

The application creates a record in BookCategories.

The Books foreign key is not yet implemented, so the current module does not verify book existence in the Books table.

## 7. SQL Features Implemented

The project demonstrates the following SQL features:

### Basic Database Operations

- CREATE TABLE
- INSERT INTO
- SELECT
- UPDATE
- DELETE
- Primary Key
- Foreign Key
- Composite Primary Key
- UNIQUE
- AUTO_INCREMENT

### Queries

- WHERE
- LIKE
- ORDER BY
- INNER JOIN
- LEFT JOIN
- IN
- EXISTS
- NOT EXISTS
- Correlated Subqueries
- Common Table Expressions (CTE)
- CASE

### Aggregation

- COUNT
- COUNT DISTINCT
- GROUP BY
- HAVING

### Advanced Database Features

- SQL VIEW
- Stored Procedure
- Trigger
- Parameterized Queries
- Transaction COMMIT and ROLLBACK

Advanced SQL examples are provided in:

`database/categories_advanced.sql`

To create these database objects after initializing the tables:

```bash
mysql -u root -p < database/categories_advanced.sql
```

## 8. CEN317E Course Coverage

| Week | Implemented Topic |
|---|---|
| Week 1 | Database application architecture |
| Week 2 | Relational model, Primary Keys, Foreign Keys |
| Week 3 | SQL DDL, DML, integrity constraints |
| Week 4 | SELECT, JOIN, nested queries, CTE |
| Week 5 | Aggregations, GROUP BY, HAVING, alternative joins |
| Week 6 | VIEW and Python database connectivity |
| Week 7 | Stored Procedures and Triggers |
| Week 8 | ER modeling and relational schema updates |

The updated Categories schema follows the revised ER diagram provided by the team.

## 9. Testing

Install testing dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the automated tests:

```bash
python -m pytest tests -q
```

The existing automated tests use mocked database calls.

Integration testing with a running MySQL database is still required to verify the updated schema and API together.

## 10. Team Integration

The complete OpenLibraryProject also includes modules for:

- Books
- Authors
- Editions
- Publishers
- Reviews
- Categories

Each module is developed as part of the shared team project.

The Categories module has been updated to follow the revised ER diagram.

### Remaining Integration Work

- Coordinate the final Books table schema.
- Add a Books foreign key to BookCategories when appropriate.
- Integrate the primary_category_id relationship in Books.
- Confirm final table and column naming conventions.
- Update ER documentation.
- Test all connected modules using MySQL.
- Merge completed feature branches into main.

## 11. Important Notes

- `schema.sql` is intended for fresh table creation.
- `categories_erd_update.sql` is intended for migrating the previous schema.
- `categories_work.sql` inserts example data and should be used carefully.
- The current application supports category creation, retrieval, updates, deletion, and book-category assignments.
- Linked books can prevent category deletion due to the existing foreign key constraint.
- The BookCategories table currently stores book IDs without enforcing a foreign key to Books.
- Full team integration and live MySQL testing remain pending.
