<!-- File owner: Arda Kabasakal -->

# Categories / BookCategories — ER Design

## Overview

The Categories module manages book categories in the OpenLibraryProject database.

The schema follows the team's updated Entity-Relationship (ER) design.

## Entity-Relationship Diagram

```mermaid
erDiagram
    Categories ||--o{ BookCategories : contains

    Categories {
        INT category_id PK
        VARCHAR name UK
        VARCHAR description
        VARCHAR age_group
        BOOLEAN is_fiction
        VARCHAR shelf_code
    }

    BookCategories {
        VARCHAR book_id PK
        INT category_id PK,FK
    }
```

## Categories Entity

The Categories table stores information about individual book categories.

Attributes:

- category_id: Primary Key, AUTO_INCREMENT
- name: Unique category name, NOT NULL
- description: Category description
- age_group: Target age group
- is_fiction: Fiction classification
- shelf_code: Shelf classification code

## BookCategories Entity

The BookCategories table represents the many-to-many relationship between Books and Categories.

A book can belong to multiple categories, and a category can contain multiple books.

The composite primary key is:

`PRIMARY KEY (book_id, category_id)`

This prevents duplicate book-category assignments.

The category_id attribute is a Foreign Key referencing Categories(category_id).

The book_id Foreign Key to Books is pending team integration.

## Primary Category

The team's ER diagram also defines a primary_category_id attribute in the Books entity.

This identifies the primary category of a book.

The relationship will be integrated with the Books module.

The team must decide whether the primary category must also appear in BookCategories.

## Schema Migration

The original Categories schema used category_name.

The updated ER diagram uses name and adds three new attributes:

- age_group
- is_fiction
- shelf_code

For existing databases, the migration is provided in:

`database/categories_erd_update.sql`

For fresh databases, the updated structure is defined in:

`database/schema.sql`

## Team Integration Status

The Categories schema and Flask endpoints have been updated.

Remaining tasks:

- Integrate the Books table.
- Add the book_id Foreign Key after confirming the Books schema.
- Coordinate the primary_category_id relationship.
- Run integration tests with MySQL.
- Merge completed changes into the main branch.

## CEN317E Course Coverage

- Weeks 1–2: Database architecture, relational model, PK and FK.
- Week 3: DDL, DML, constraints, CRUD.
- Weeks 4–5: Joins, subqueries, aggregations, CTE.
- Week 6: Views and Python database access.
- Week 7: Stored Procedures and Triggers.
- Week 8: ER modeling and relational schema design.
