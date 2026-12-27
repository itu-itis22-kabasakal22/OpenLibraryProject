"""Mehmet Zeytin – team routes. Arda Uruş (820230318) – Reviews integration.

One blueprint serves both installations. Keep the original screens on the
pre-migration schema until an operator explicitly runs reviews_migrate.sql.
"""
import mysql.connector
from flask import abort, flash, g, redirect, render_template, request, url_for

from database import get_connection
from reviews_legacy import create_review, delete_review, get_review, list_reviews, update_review
from reviews_web import create_reviews_blueprint

bp = create_reviews_blueprint(get_connection)


@bp.before_request
def select_reviews_layout():
    # Read metadata only. Never run DDL during a web request.
    with g.reviews_db.cursor(buffered=True) as cursor:
        cursor.execute("SELECT * FROM Reviews LIMIT 0")
        legacy = "review_text" in cursor.column_names and "revision" not in cursor.column_names

    endpoint = request.endpoint
    if endpoint == "reviews.index":
        if legacy:
            return legacy_index()
        return None

    is_old_url = endpoint in {"reviews.edit", "reviews.save", "reviews.remove"}
    if legacy == is_old_url:
        return None
    # A form opened on the other schema must never bypass the revision check.
    if request.method == "POST":
        abort(409, "The review form has changed. Reopen it from the review list.")
    review_id = request.view_args.get("review_id")
    if endpoint == "reviews.edit":
        return redirect(url_for("reviews.form", review_id=review_id))
    if endpoint == "reviews.form" and review_id is not None:
        return redirect(url_for("reviews.edit", review_id=review_id))
    return redirect(url_for("reviews.index"))


def check_id(review_id):
    if not 1 <= review_id <= 2147483647:
        abort(404)


def legacy_index():
    selected = request.args.get("book_id", "").strip()
    with g.reviews_db.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT book_id, title FROM Books ORDER BY title, book_id")
        titles = {row["book_id"]: row["title"] for row in cursor.fetchall()}
        if selected and selected not in titles:
            abort(404)
        rows = list_reviews(cursor, selected or None)
    return render_template("reviews.html", rows=rows, titles=titles, selected=selected)


@bp.get("/edit/<int:review_id>")
def edit(review_id):
    check_id(review_id)
    with g.reviews_db.cursor(dictionary=True) as cursor:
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
    with g.reviews_db.cursor(dictionary=True) as cursor:
        try:
            rating = form.get("rating", "")
            if len(form.getlist("rating")) != 1 or rating not in ("1", "2", "3", "4", "5"):
                raise ValueError("Choose a rating from 1 to 5.")
            fields = dict(rating=int(rating), review_title=form.get("review_title", "").strip() or None,
                          review_text=form.get("review_text", "").strip() or None)
            if review_id is None:
                create_review(cursor, form.get("book_id"), form.get("reviewer_name"), **fields)
            elif not update_review(cursor, review_id, **fields):
                abort(404)
            g.reviews_db.commit()
        except (ValueError, mysql.connector.Error) as exc:
            g.reviews_db.rollback()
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
    with g.reviews_db.cursor(dictionary=True) as cursor:
        if not delete_review(cursor, review_id):
            abort(404)
        g.reviews_db.commit()
    flash("Review deleted.", "success")
    return redirect(url_for("reviews.index"))
