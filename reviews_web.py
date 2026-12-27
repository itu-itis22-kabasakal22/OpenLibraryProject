"""Reviews web pages. Arda Uruş | 820230318."""
import secrets
from contextlib import contextmanager
from datetime import date

import mysql.connector
from flask import (
    Blueprint, abort, current_app, flash, g, redirect, render_template, request, session, url_for,
)

import reviews


def _revision():
    value = request.form.get("revision", "")
    if not value.isascii() or not value.isdecimal() or len(value) > 10 or int(value) < 1:
        abort(400, "The review version is missing. Reopen the review and try again.")
    return int(value)


def _fields(form):
    ratings = form.getlist("rating")
    if len(ratings) != 1 or ratings[0] not in ("1", "2", "3", "4", "5"):
        raise ValueError("Choose a whole number of stars from 1 to 5.")
    try:
        reviewed = date.fromisoformat(form.get("review_date", ""))
    except ValueError:
        raise ValueError("Choose a valid review date.") from None
    if form.getlist("is_recommended") not in ([], ["1"]):
        raise ValueError("Invalid recommendation.")
    return dict(
        reviewer_name=form.get("reviewer_name", ""),
        rating=int(ratings[0]),
        review_title=form.get("review_title", "").strip() or None,
        review_text=form.get("comment", "").strip() or None,
        review_date=reviewed,
        is_recommended="is_recommended" in form,
    )


def create_reviews_blueprint(connect):
    bp = Blueprint("reviews", __name__, url_prefix="/reviews")

    @contextmanager
    def transaction():
        db = g.reviews_db
        try:
            with db.cursor(dictionary=True) as cursor:
                yield cursor
            if request.method == "POST":
                db.commit()
        except Exception:
            db.rollback()
            raise

    @bp.before_request
    def protect_forms():
        if request.method == "POST":
            token = request.form.get("csrf_token", "")
            expected = session.get("reviews_token")
            if not expected or not token.isascii() or not secrets.compare_digest(token, expected):
                abort(400, "This form has expired. Open the review list to try again.")
        elif "reviews_token" not in session:
            session["reviews_token"] = secrets.token_urlsafe(32)

    @bp.before_request
    def open_connection():
        g.reviews_db = connect()

    @bp.teardown_request
    def close_connection(error):
        db = g.pop("reviews_db", None)
        if db is not None:
            db.close()

    def filter_args():
        # Keep the current filter after a successful edit or cancellation.
        return {k: request.args[k] for k in ("book_id", "q", "recommended", "page")
                if request.args.get(k)}

    @bp.context_processor
    def navigation():
        args = filter_args()
        return dict(filters=args, back=url_for("reviews.index", **args),
                    csrf_token=session.get("reviews_token"), today=date.today(),
                    books_available="books.index" in current_app.view_functions)

    @bp.errorhandler(mysql.connector.Error)
    def database_error(error):
        if error.errno == 1452:
            return render_template("reviews/error.html", message="This book no longer exists."), 409
        current_app.logger.exception("Reviews database operation failed")
        message = "Reviews are unavailable. Check the database connection and Reviews setup."
        return render_template("reviews/error.html", message=message), 503

    @bp.errorhandler(400)
    @bp.errorhandler(404)
    @bp.errorhandler(409)
    def form_error(error):
        return render_template("reviews/error.html", message=error.description), error.code

    @bp.get("", strict_slashes=False)
    def index():
        book_id = request.args.get("book_id", "").strip()
        q = request.args.get("q", "").strip()
        if len(book_id) > 32 or len(q) > 120:
            abort(400, "Use a valid book ID and a search term of up to 120 characters.")
        recommended = request.args.get("recommended") == "1"
        with transaction() as cur:
            cur.execute("SELECT book_id, title FROM Books ORDER BY title, book_id")
            books = cur.fetchall()
            if book_id and not any(book["book_id"] == book_id for book in books):
                abort(404, "This book could not be found.")
            rows, summary, page, pages = reviews.review_page(
                cur, book_id=book_id, search=q, recommended=recommended,
                page=request.args.get("page", 1, type=int),
            )
        return render_template(
            "reviews/list.html", books=books, rows=rows, summary=summary,
            book_id=book_id, q=q, recommended=recommended, page=page, pages=pages,
        )

    def load_review(cur, review_id):
        if not 1 <= review_id <= 2147483647:
            abort(404, "This review could not be found.")
        row = reviews.get_review(cur, review_id)
        if not row:
            abort(404, "This review could not be found.")
        return row

    def saved(message):
        flash(message, "reviews")
        return redirect(url_for("reviews.index", **filter_args()), code=303)

    @bp.route("/new", methods=["GET", "POST"])
    @bp.route("/<int:review_id>/edit", methods=["GET", "POST"])
    def form(review_id=None):
        row = None
        books = []
        data = request.form
        try:
            with transaction() as cur:
                if review_id is not None:
                    row = load_review(cur, review_id)
                else:
                    cur.execute("SELECT book_id, title FROM Books ORDER BY title, book_id")
                    books = cur.fetchall()
                if request.method != "POST":
                    data = ({**row, "comment": row["review_text"]} if row else
                            {"book_id": request.args.get("book_id"), "review_date": date.today()})
                    return render_template(
                        "reviews/form.html", review=row, books=books, data=data,
                    )
                values = _fields(data)
                if row:
                    updated = reviews.update_review(cur, review_id, revision=_revision(), **values)
                    if not updated:
                        abort(409, "This review has changed. Reopen it before saving your edit.")
                else:
                    book_id = data.get("book_id")
                    if not any(b["book_id"] == book_id for b in books):
                        raise ValueError("Choose an existing book.")
                    reviews.create_review(cur, book_id, **values)
        except ValueError as exc:
            return render_template(
                "reviews/form.html", review=row, books=books, data=data, error=str(exc),
            ), 400
        return saved("Review updated." if row else "Review added.")

    @bp.route("/<int:review_id>/delete", methods=["GET", "POST"])
    def delete(review_id):
        with transaction() as cur:
            row = load_review(cur, review_id)
            if request.method == "GET":
                return render_template("reviews/delete.html", review=row)
            if not reviews.delete_review(cur, review_id, revision=_revision()):
                abort(409, "This review has changed. Read the latest version before deleting it.")
        return saved("Review deleted.")

    return bp
