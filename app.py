# Owner: Bora Bayram (820220318) - Publishers / Editions integration
"""Shared Flask application for Categories, Publishers and Editions.

Categories keeps its JSON API. Publishers and Editions use the team's HTML
management screens. All database values are passed with parameterized SQL.
"""

import os
import secrets

import mysql.connector
from dotenv import load_dotenv
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

from books import create_books_blueprint
from review_routes import bp as reviews_bp
from database import get_connection

from editions import (
    add_edition,
    delete_edition,
    get_all_books,
    get_all_editions,
    get_edition_by_id,
    update_edition,
)
from publishers import (
    add_publisher,
    delete_publisher,
    get_all_publishers,
    get_publisher_by_id,
    update_publisher,
)

load_dotenv()

app = Flask(__name__)
# Arda Uruş (820230318) — signed Reviews forms use the shared Flask session.
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)


# ---------------------------------------------------------------------------
# Categories / BookCategories module
# Developed by: Arda Kabasakal (820220718)
# Shared database helpers for the Categories JSON API
# ---------------------------------------------------------------------------

def connect():
    """Use the same environment-based connection settings as all CRUD modules."""
    return get_connection()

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


# ---------------------------------------------------------------------------
# Input parsing and validation
# ---------------------------------------------------------------------------

def text(name):
    value = request.form.get(name, "").strip()
    return value or None


def number(name):
    value = text(name)
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a whole number.") from exc


def publisher_form():
    name = text("name")
    if not name:
        raise ValueError("Publisher name is required.")
    year = number("founded_year")
    if year is not None and not 1000 <= year <= 9999:
        raise ValueError("Founded year must be between 1000 and 9999.")
    return (
        name,
        text("country"),
        text("city"),
        text("website"),
        text("description"),
        year,
    )


def edition_form():
    book_id = text("book_id")
    title = text("title")
    if not book_id:
        raise ValueError("Please select a book.")
    if not title:
        raise ValueError("Edition title is required.")

    publish_year = number("publish_year")
    if publish_year is not None and not 1000 <= publish_year <= 9999:
        raise ValueError("Publish year must be between 1000 and 9999.")

    page_count = number("page_count")
    if page_count is not None and page_count < 1:
        raise ValueError("Page count must be a positive number.")

    return (
        book_id,
        number("publisher_id"),
        title,
        publish_year,
        text("isbn"),
        page_count,
        text("language"),
        text("format"),
    )


def run_html_action(action, *values):
    """Run a CRUD action and show a safe message on HTML pages."""
    try:
        action(*values)
        flash("Operation completed successfully.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    except mysql.connector.Error as exc:
        if exc.errno == 1062:
            flash("A record with this unique value already exists.", "error")
        elif exc.errno == 1451:
            flash("This record is referenced by another table and cannot be deleted.", "error")
        elif exc.errno == 1452:
            flash("The selected Book or Publisher does not exist.", "error")
        else:
            app.logger.exception("Database operation failed")
            flash("Database operation failed. Check the server log.", "error")

def run_html_form_action(action, parser, *prefix):
    """Parse a browser form and report validation errors without crashing."""
    try:
        values = parser()
    except ValueError as exc:
        flash(str(exc), "error")
        return
    run_html_action(action, *prefix, *values)


# ---------------------------------------------------------------------------
# Categories JSON API (preserved from the existing main-branch application)
# ---------------------------------------------------------------------------

app.register_blueprint(create_books_blueprint(select_all, execute_write))
app.register_blueprint(reviews_bp)
app.jinja_env.globals['reviews_enabled'] = True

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
    return render_template("home.html")


@app.get("/api")
def api_index():
    return jsonify(project="OpenLibraryProject", modules=["Categories", "Books", "Publishers", "Editions", "Reviews"])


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
        "SELECT * FROM CategoryBookCounts ORDER BY book_count DESC, name"
    ))


@app.get("/categories/unused")
def unused_categories():
    return jsonify(select_all(
        "SELECT category_id, name FROM CategoryBookCounts WHERE book_count = 0 ORDER BY name"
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
        """SELECT b.book_id, b.title,
                  (b.primary_category_id <=> a.category_id) AS is_primary,
                  (bc.book_id IS NOT NULL) AS has_link
           FROM AllBookCategories a
           JOIN Books b ON b.book_id = a.book_id
           LEFT JOIN BookCategories bc ON bc.book_id = a.book_id
                                      AND bc.category_id = a.category_id
           WHERE a.category_id = %s ORDER BY b.book_id""",
        (category_id,),
    )
    return jsonify(category_id=category_id,
                   books=rows, book_ids=[row["book_id"] for row in rows])


@app.post("/categories/<int:category_id>/books")
def link_book(category_id):
    data = request.get_json(silent=True)
    book_id = data.get("book_id") if isinstance(data, dict) else None
    if not isinstance(book_id, str) or not 1 <= len(book_id.strip()) <= 32:
        raise ValueError("book_id must have 1 to 32 characters.")
    if get_category(category_id) is None:
        return jsonify(error="Category not found."), 404
    book_id = book_id.strip()
    _, affected = execute_write(
        """INSERT INTO BookCategories(book_id, category_id)
           SELECT book_id, %s FROM Books
           WHERE book_id = %s AND (primary_category_id IS NULL OR primary_category_id <> %s)""",
        (category_id, book_id, category_id),
    )
    if not affected:
        if not select_all("SELECT book_id FROM Books WHERE book_id = %s", (book_id,)):
            return jsonify(error="Book not found."), 404
        return jsonify(error="This is already the primary category."), 409
    return jsonify(book_id=book_id, category_id=category_id), 201


@app.delete("/categories/<int:category_id>/books/<book_id>")
def unlink_book(category_id, book_id):
    _, affected = execute_write(
        "DELETE FROM BookCategories WHERE book_id = %s AND category_id = %s",
        (book_id, category_id),
    )
    if affected == 0:
        if select_all("SELECT book_id FROM Books WHERE book_id = %s AND primary_category_id = %s",
                      (book_id, category_id)):
            return jsonify(error="Change the primary category in Edit book."), 409
        return jsonify(error="Link not found."), 404
    return "", 204


@app.get("/publishers")
def publishers_page():
    search_term = request.args.get("q", "")
    return render_template(
        "publisher.html",
        publishers=get_all_publishers(search_term),
        search_term=search_term,
    )


@app.post("/publishers/add")
def add_publisher_route():
    run_html_form_action(add_publisher, publisher_form)
    return redirect(url_for("publishers_page"))


@app.get("/publishers/edit/<int:publisher_id>")
def edit_publisher_route(publisher_id):
    publisher = get_publisher_by_id(publisher_id)
    if publisher is None:
        return "Publisher not found", 404
    return render_template("edit_publisher.html", publisher=publisher)


@app.post("/publishers/update/<int:publisher_id>")
def update_publisher_route(publisher_id):
    run_html_form_action(update_publisher, publisher_form, publisher_id)
    return redirect(url_for("publishers_page"))


@app.post("/publishers/delete/<int:publisher_id>")
def delete_publisher_route(publisher_id):
    run_html_action(delete_publisher, publisher_id)
    return redirect(url_for("publishers_page"))


# ---------------------------------------------------------------------------
# Editions HTML management (CRUD)
# ---------------------------------------------------------------------------

@app.get("/editions")
def editions_page():
    search_term = request.args.get("q", "")
    return render_template(
        "editions.html",
        editions=get_all_editions(search_term),
        books=get_all_books(),
        publishers=get_all_publishers(),
        search_term=search_term,
    )


@app.post("/editions/add")
def add_edition_route():
    run_html_form_action(add_edition, edition_form, text("edition_id"))
    return redirect(url_for("editions_page"))


@app.get("/editions/edit/<edition_id>")
def edit_edition_route(edition_id):
    edition = get_edition_by_id(edition_id)
    if edition is None:
        return "Edition not found", 404
    return render_template(
        "edit_edition.html",
        edition=edition,
        books=get_all_books(),
        publishers=get_all_publishers(),
    )


@app.post("/editions/update/<edition_id>")
def update_edition_route(edition_id):
    run_html_form_action(update_edition, edition_form, edition_id)
    return redirect(url_for("editions_page"))


@app.post("/editions/delete/<edition_id>")
def delete_edition_route(edition_id):
    run_html_action(delete_edition, edition_id)
    return redirect(url_for("editions_page"))


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
