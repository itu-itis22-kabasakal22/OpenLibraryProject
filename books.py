# Mehmet Zeytin - 820240722
from urllib.parse import urlsplit

import mysql.connector
from flask import Blueprint, abort, current_app, redirect, render_template, request, url_for


def parse_year(value):
    if not value:
        return None
    if len(value) > 4 or not value.isascii() or not value.isdigit():
        raise ValueError("Enter a year between 1 and 9999.")
    year = int(value)
    if year == 0:
        raise ValueError("Enter a year between 1 and 9999.")
    return year


def validate_book_id(book_id):
    if not 1 <= len(book_id) <= 32 or book_id.lower() == "add":
        raise ValueError("Use 1–32 characters. The ID 'add' is reserved.")
    for char in book_id:
        if not char.isascii() or not (char.isalnum() or char in "_-"):
            raise ValueError("Use only English letters, digits, underscores or hyphens.")


def book_values(form):
    title = form.get("title", "").strip()
    category = form.get("primary_category_id", "").strip()
    description = form.get("description", "").strip()
    language = form.get("language", "").strip()
    cover = form.get("cover_url", "").strip()
    year = parse_year(form.get("publish_year", "").strip())
    if not 1 <= len(title) <= 500:
        raise ValueError("Title must contain 1 to 500 characters.")
    if category and (not category.isdecimal() or len(category) > 10 or int(category) > 2147483647):
        raise ValueError("Choose a valid category.")
    if len(description) > 2000 or len(language) > 50:
        raise ValueError("Description or language exceeds the character limit.")
    if cover:
        url = urlsplit(cover)
        if len(cover) > 500 or url.scheme not in ("http", "https") or not url.hostname:
            raise ValueError("Enter a valid HTTP or HTTPS cover URL.")
    return (int(category) if category else None, title, description or None,
            year, language or None, cover or None)


def create_books_blueprint(select_all, execute_write):
    bp = Blueprint("books", __name__, url_prefix="/books")

    @bp.context_processor
    def layout():
        base = current_app.jinja_env.select_template(["base.html", "books/base.html"])
        return {"books_base": base}

    def read_categories(sql, params=()):
        try:
            return select_all(sql, params)
        except mysql.connector.Error as error:
            if error.errno != 1054:
                raise
            return select_all(sql.replace("c.name", "c.category_name"), params)

    book_query = """SELECT b.*, c.name AS category_name
                    FROM Books b LEFT JOIN Categories c
                    ON b.primary_category_id = c.category_id"""

    def category_options():
        return read_categories("SELECT c.category_id, c.name AS category_name FROM Categories c ORDER BY c.name")

    def get_all_books(title, language, year, category):
        sql = book_query + " WHERE 1=1"
        params = []
        if title:
            sql += " AND b.title LIKE %s"
            params.append("%" + title + "%")
        if language:
            sql += " AND b.language = %s"
            params.append(language)
        if year:
            sql += " AND b.publish_year = %s"
            params.append(year)
        if category:
            if not category.isdecimal() or len(category) > 10 or not 1 <= int(category) <= 2147483647:
                raise ValueError("Choose a valid category.")
            sql += """ AND b.book_id IN (
                           SELECT book_id FROM AllBookCategories WHERE category_id = %s
                       )"""
            params.append(int(category))
        return read_categories(sql + " ORDER BY b.title, b.book_id", tuple(params))

    def get_book_by_id(book_id):
        rows = read_categories(book_query + " WHERE b.book_id = %s", (book_id,))
        if not rows:
            abort(404)
        return rows[0]

    @bp.get("")
    def index():
        filters = request.args
        error = None
        try:
            books = get_all_books(filters.get("q", "").strip(),
                                  filters.get("language", "").strip(),
                                  parse_year(filters.get("year", "").strip()),
                                  filters.get("category_id", "").strip())
        except ValueError as exc:
            books, error = [], str(exc)
        languages = select_all("SELECT DISTINCT language FROM Books WHERE language IS NOT NULL ORDER BY language")
        return render_template("books/list.html", books=books, languages=languages,
                               categories=category_options(), filters=filters, error=error), 400 if error else 200

    @bp.get("/<book_id>")
    def detail(book_id):
        return detail_page(book_id)

    def detail_page(book_id, error=None):
        book = get_book_by_id(book_id)
        extras = read_categories(
            """SELECT c.name AS category_name FROM BookCategories bc
               JOIN Categories c ON c.category_id = bc.category_id
               WHERE bc.book_id = %s AND NOT (bc.category_id <=> %s)
               ORDER BY c.name""",
            (book_id, book.get("primary_category_id")),
        )
        ratings = select_all(
            """SELECT COUNT(*) AS review_count, ROUND(AVG(rating), 1) AS average_rating
               FROM Reviews WHERE book_id = %s""", (book_id,)
        )[0]
        editions = select_all(
            """SELECT e.edition_id, e.title, e.publish_year, e.language, e.format, e.isbn,
                      p.name AS publisher_name
               FROM editions e LEFT JOIN publishers p ON p.publisher_id = e.publisher_id
               WHERE e.book_id = %s ORDER BY e.publish_year DESC, e.edition_id""",
            (book_id,),
        )
        return render_template("books/detail.html", book=book, extras=extras,
                               ratings=ratings, editions=editions, error=error)

    def form_page(book, editing, error=None, status=200):
        return render_template("books/form.html", book=book, editing=editing,
                               categories=category_options(), error=error), status

    @bp.get("/add")
    def new_book():
        return form_page({}, False)

    @bp.get("/edit/<book_id>")
    def edit_book(book_id):
        return form_page(get_book_by_id(book_id), True)

    @bp.post("/add")
    @bp.post("/update/<book_id>")
    def save_book(book_id=None):
        editing = book_id is not None
        form = request.form.to_dict()
        if editing:
            book_id = get_book_by_id(book_id)["book_id"]
        else:
            book_id = form.get("book_id", "").strip()
        form["book_id"] = book_id
        try:
            values = book_values(form)
            if editing:
                execute_write("""UPDATE Books SET primary_category_id=%s, title=%s,
                                 description=%s, publish_year=%s, language=%s, cover_url=%s
                                 WHERE book_id=%s""", values + (book_id,))
            else:
                validate_book_id(book_id)
                execute_write("""INSERT INTO Books (book_id, primary_category_id, title,
                                 description, publish_year, language, cover_url)
                                 VALUES (%s, %s, %s, %s, %s, %s, %s)""", (book_id,) + values)
        except ValueError as error:
            return form_page(form, editing, str(error), 400)
        except mysql.connector.Error as error:
            if error.errno == 1062:
                return form_page(form, editing, "That book ID already exists.", 409)
            if error.errno == 1452:
                return form_page(form, editing, "Choose an existing category.", 409)
            raise
        return redirect(url_for("books.detail", book_id=book_id))

    @bp.post("/delete/<book_id>")
    def delete_book(book_id):
        try:
            _, count = execute_write("DELETE FROM Books WHERE book_id = %s", (book_id,))
        except mysql.connector.Error as error:
            if error.errno != 1451:
                raise
            return detail_page(book_id, "This book has linked records. Remove those links first."), 409
        if not count:
            abort(404)
        return redirect(url_for("books.index"))

    return bp
