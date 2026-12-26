import mysql.connector
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from database import get_connection
from reviews import create_review, delete_review, get_review, list_reviews, update_review

bp = Blueprint("reviews", __name__, url_prefix="/reviews")


def check_id(review_id):
    if not 1 <= review_id <= 2147483647:
        abort(404)


@bp.get("")
def index():
    selected = request.args.get("book_id", "").strip()
    with get_connection() as db, db.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT book_id, title FROM Books ORDER BY title, book_id")
        titles = {row["book_id"]: row["title"] for row in cursor.fetchall()}
        if selected and selected not in titles:
            abort(404)
        rows = list_reviews(cursor, selected or None)
    return render_template("reviews.html", rows=rows, titles=titles, selected=selected)


@bp.get("/edit/<int:review_id>")
def edit(review_id):
    check_id(review_id)
    with get_connection() as db, db.cursor(dictionary=True) as cursor:
        row = get_review(cursor, review_id)
        if not row:
            abort(404)
        cursor.execute("SELECT title FROM Books WHERE book_id=%s", (row["book_id"],))
        book = cursor.fetchone()
    return render_template("edit_review.html", review=row, book=book)


@bp.post("/add")
@bp.post("/update/<int:review_id>")
def save(review_id=None):
    if review_id is not None:
        check_id(review_id)
    form = request.form
    with get_connection() as db, db.cursor(dictionary=True) as cursor:
        try:
            rating = form.get("rating", "")
            if rating not in ("1", "2", "3", "4", "5"):
                raise ValueError("Choose a rating from 1 to 5.")
            fields = dict(rating=int(rating), review_title=form.get("review_title", "").strip() or None,
                          review_text=form.get("review_text", "").strip() or None)
            if review_id is None:
                create_review(cursor, form.get("book_id"), form.get("reviewer_name"), **fields)
            elif not update_review(cursor, review_id, **fields):
                abort(404)
            db.commit()
        except (ValueError, mysql.connector.Error) as exc:
            db.rollback()
            if isinstance(exc, mysql.connector.Error) and exc.errno != 1452:
                raise
            error = str(exc) if isinstance(exc, ValueError) else "Choose an existing book."
            cursor.execute("SELECT book_id, title FROM Books ORDER BY title, book_id")
            titles = {row["book_id"]: row["title"] for row in cursor.fetchall()}
            if review_id is None:
                return render_template("reviews.html", rows=list_reviews(cursor), titles=titles,
                                       selected="", review=form, form_error=error), 400
            row = get_review(cursor, review_id)
            if not row:
                abort(404)
            for key in ("review_title", "review_text", "rating"):
                row[key] = form.get(key, "")
            return render_template("edit_review.html", review=row,
                                   book={"title": titles.get(row["book_id"])}, error=error), 400
    flash("Review added." if review_id is None else "Review updated.", "success")
    return redirect(url_for("reviews.index"))


@bp.post("/delete/<int:review_id>")
def remove(review_id):
    check_id(review_id)
    with get_connection() as db, db.cursor(dictionary=True) as cursor:
        if not delete_review(cursor, review_id):
            abort(404)
        db.commit()
    flash("Review deleted.", "success")
    return redirect(url_for("reviews.index"))
