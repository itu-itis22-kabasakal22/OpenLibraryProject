# File owner: Arda Kabasakal
"""Flask endpoints for the OpenLibraryProject category module.

Uses the team's existing Categories / BookCategories tables (MySQL 8).
SQL parameters prevent injection; there is deliberately no ORM.
"""
import os

import mysql.connector
from flask import Flask, jsonify, request, render_template

app = Flask(__name__)


def connect():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "openlibrary_db"),
    )


def select_all(sql, params=()):
    db = connect()
    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        if cursor is not None:
            cursor.close()
        db.close()


def execute_write(sql, params=()):
    db = connect()
    cursor = None
    try:
        cursor = db.cursor()
        cursor.execute(sql, params)
        rows_affected = cursor.rowcount
        new_id = cursor.lastrowid
        db.commit()
        return new_id, rows_affected
    except Exception:
        db.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        db.close()


def get_category(category_id):
    rows = select_all(
        "SELECT category_id, name, description, "
        "age_group, is_fiction, shelf_code "
        "FROM Categories WHERE category_id = %s",
        (category_id,),
    )
    return rows[0] if rows else None


def parse_category(data):
    if not isinstance(data, dict):
        raise ValueError("Provide a JSON object.")

    name = data.get("name")
    description = data.get("description")
    age_group = data.get("age_group")
    is_fiction = data.get("is_fiction")
    shelf_code = data.get("shelf_code")

    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
        raise ValueError("Invalid category name.")

    if description is not None and (
        not isinstance(description, str) or len(description) > 255
    ):
        raise ValueError("Invalid description.")

    if age_group is not None and (
        not isinstance(age_group, str) or len(age_group) > 50
    ):
        raise ValueError("Invalid age_group.")

    if is_fiction is not None and not isinstance(is_fiction, bool):
        raise ValueError("is_fiction must be true or false.")

    if shelf_code is not None and (
        not isinstance(shelf_code, str) or len(shelf_code) > 30
    ):
        raise ValueError("Invalid shelf_code.")

    return name.strip(), description, age_group, is_fiction, shelf_code


@app.errorhandler(ValueError)
def bad_request(error):
    return jsonify(error=str(error)), 400


@app.errorhandler(mysql.connector.Error)
def db_error(error):
    if error.errno in (1062, 1451, 1452):
        return jsonify(error="Duplicate value or foreign-key conflict."), 409
    app.logger.exception("Database operation failed")
    return jsonify(error="Database operation failed."), 500


@app.get("/")
def index():
    return jsonify(project="OpenLibraryProject", module="Categories")

@app.get("/categories/ui")
def categories_ui():
    return render_template("categories.html")


@app.get("/categories")
def list_categories():
    term = request.args.get("q", "")
    rows = select_all(
        "SELECT category_id, name, description, "
        "age_group, is_fiction, shelf_code "
        "FROM Categories WHERE name LIKE %s ORDER BY name",
        (f"%{term}%",),
    )
    return jsonify(rows)


@app.get("/categories/stats")
def category_statistics():
    return jsonify(select_all(
        """SELECT c.category_id, c.name,
                  COUNT(bc.book_id) AS book_count
           FROM Categories c
           LEFT JOIN BookCategories bc
             ON bc.category_id = c.category_id
           GROUP BY c.category_id, c.name
           ORDER BY book_count DESC, c.name"""
    ))


@app.get("/categories/unused")
def unused_categories():
    return jsonify(select_all(
        """SELECT c.category_id, c.name
           FROM Categories c
           WHERE NOT EXISTS (
               SELECT 1 FROM BookCategories bc
               WHERE bc.category_id = c.category_id
           )
           ORDER BY c.name"""
    ))


@app.post("/categories")
def create_category():
    values = parse_category(request.get_json(silent=True))

    category_id, _ = execute_write(
        """INSERT INTO Categories
        (name, description, age_group, is_fiction, shelf_code)
        VALUES (%s, %s, %s, %s, %s)""",
        values,
    )

    return jsonify(get_category(category_id)), 201


@app.get("/categories/<int:category_id>")
def read_category(category_id):
    category = get_category(category_id)
    if category is None:
        return jsonify(error="Category not found."), 404
    return jsonify(category)


@app.put("/categories/<int:category_id>")
def update_category(category_id):
    values = parse_category(request.get_json(silent=True))

    if get_category(category_id) is None:
        return jsonify(error="Category not found."), 404

    execute_write(
        """UPDATE Categories
        SET name = %s,
            description = %s,
            age_group = %s,
            is_fiction = %s,
            shelf_code = %s
        WHERE category_id = %s""",
        (*values, category_id),
    )

    return jsonify(get_category(category_id))

@app.delete("/categories/<int:category_id>")
def delete_category(category_id):
    if get_category(category_id) is None:
        return jsonify(error="Category not found."), 404
    execute_write("DELETE FROM Categories WHERE category_id = %s", (category_id,))
    return "", 204


@app.get("/categories/<int:category_id>/books")
def books_in_category(category_id):
    if get_category(category_id) is None:
        return jsonify(error="Category not found."), 404
    rows = select_all(
        "SELECT book_id FROM BookCategories "
        "WHERE category_id = %s ORDER BY book_id",
        (category_id,),
    )
    return jsonify(category_id=category_id,
                   book_ids=[row["book_id"] for row in rows])


@app.post("/categories/<int:category_id>/books")
def link_book(category_id):
    data = request.get_json(silent=True)
    book_id = data.get("book_id") if isinstance(data, dict) else None
    if not isinstance(book_id, str) or not 1 <= len(book_id.strip()) <= 32:
        raise ValueError("book_id must have 1 to 32 characters.")
    if get_category(category_id) is None:
        return jsonify(error="Category not found."), 404
    book_id = book_id.strip()
    execute_write(
        "INSERT INTO BookCategories(book_id, category_id) VALUES (%s, %s)",
        (book_id, category_id),
    )
    return jsonify(book_id=book_id, category_id=category_id), 201


@app.delete("/categories/<int:category_id>/books/<book_id>")
def unlink_book(category_id, book_id):
    _, affected = execute_write(
        "DELETE FROM BookCategories WHERE book_id = %s AND category_id = %s",
        (book_id, category_id),
    )
    if affected == 0:
        return jsonify(error="Link not found."), 404
    return "", 204


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
