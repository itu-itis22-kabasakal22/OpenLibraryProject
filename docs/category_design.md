# Categories / BookCategories relational design

```mermaid
erDiagram
    Categories ||--o{ BookCategories : contains
    Categories {
        INT category_id PK
        VARCHAR category_name UK
        VARCHAR description
    }
    BookCategories {
        VARCHAR book_id PK
        INT category_id PK,FK
    }
```

The category module stores unique category names. Each `BookCategories` row
assigns one book ID to one category. Its composite primary key
`(book_id, category_id)` prevents duplicate assignments. The category ID
references `Categories.category_id`.

## Current team integration status

The existing `database/schema.sql` already contains the two tables.
There is no full Books table yet in this repository. Hence book IDs are
stored as `VARCHAR(32)` but are **not yet protected by a foreign key to Books**.

The API returns book IDs, not titles, until the Books module is integrated.
Deleting a category with linked books fails under the existing foreign key:
unlink first or coordinate a schema migration with the group.

## Coverage

- Week 1: three-tier application idea (API / SQL / database).
- Week 2: relational model, candidate keys and referential integrity.
- Week 3: DDL/DML, PK/FK/UNIQUE constraints, CRUD.
- Week 4: joins, nested/correlated subqueries, IN/EXISTS/CTE.
- Week 5: COUNT, GROUP BY/HAVING, LEFT JOIN.
- Week 6: views and Python application SQL access.
- Week 7: MySQL stored procedure and trigger.
