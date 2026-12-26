"""Flask endpoints for the OpenLibraryProject category module.

Uses the team's existing Categories / BookCategories tables (MySQL 8).
SQL parameters prevent injection; there is deliberately no ORM.
"""
import os
import secrets

import mysql.connector
from flask import Flask, jsonify, request

from reviews_web import create_reviews_blueprint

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
        "SELECT category_id, category_name, description "
        "FROM Categories WHERE category_id = %s",
        (category_id,),
    )
    return rows[0] if rows else None


def parse_category(data):
    if not isinstance(data, dict):
        raise ValueError("Provide a JSON object.")
    name = data.get("category_name")
    description = data.get("description")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
        raise ValueError("category_name must have 1 to 100 characters.")
    if description is not None and (
        not isinstance(description, str) or len(description) > 255
    ):
        raise ValueError("description must be a string of at most 255 characters.")
    return name.strip(), description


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


@app.get("/categories")
def list_categories():
    term = request.args.get("q", "")
    rows = select_all(
        "SELECT category_id, category_name, description "
        "FROM Categories WHERE category_name LIKE %s ORDER BY category_name",
        (f"%{term}%",),
    )
    return jsonify(rows)


@app.get("/categories/stats")
def category_statistics():
    return jsonify(select_all(
        """SELECT c.category_id, c.category_name,
                  COUNT(bc.book_id) AS book_count
           FROM Categories c
           LEFT JOIN BookCategories bc
             ON bc.category_id = c.category_id
           GROUP BY c.category_id, c.category_name
           ORDER BY book_count DESC, c.category_name"""
    ))


@app.get("/categories/unused")
def unused_categories():
    return jsonify(select_all(
        """SELECT c.category_id, c.category_name
           FROM Categories c
           WHERE NOT EXISTS (
               SELECT 1 FROM BookCategories bc
               WHERE bc.category_id = c.category_id
           )
           ORDER BY c.category_name"""
    ))


@app.post("/categories")
def create_category():
    name, description = parse_category(request.get_json(silent=True))
    category_id, _ = execute_write(
        "INSERT INTO Categories(category_name, description) VALUES (%s, %s)",
        (name, description),
    )
    return jsonify(category_id=category_id, category_name=name,
                   description=description), 201


@app.get("/categories/<int:category_id>")
def read_category(category_id):
    category = get_category(category_id)
    if category is None:
        return jsonify(error="Category not found."), 404
    return jsonify(category)


@app.put("/categories/<int:category_id>")
def update_category(category_id):
    name, description = parse_category(request.get_json(silent=True))
    if get_category(category_id) is None:
        return jsonify(error="Category not found."), 404
    execute_write(
        "UPDATE Categories SET category_name = %s, description = %s "
        "WHERE category_id = %s",
        (name, description, category_id),
    )
    return jsonify(category_id=category_id, category_name=name,
                   description=description)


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


# Arda Uruş | 820230318 | Reviews registration and signed review forms
app.secret_key = app.secret_key or os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.register_blueprint(create_reviews_blueprint(connect))


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
