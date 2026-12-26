"""Reviews SQL and validation. Arda Uruş | 820230318.

The caller controls the transaction. Keep the original Python review_text
argument while using the ER diagram's comment column in MySQL.
"""
from datetime import date

_JOIN = " FROM Reviews AS r JOIN Books AS b ON b.book_id = r.book_id"
_SELECT = """SELECT r.review_id, r.book_id, b.title AS book_title,
                    r.reviewer_name, r.rating, r.review_title,
                    r.`comment` AS review_text, r.created_at, r.review_date,
                    r.is_recommended, r.revision""" + _JOIN


def _required_text(value, field, limit):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        raise ValueError(f"{field} must have 1 to {limit} characters.")
    return value.strip()


def _validate_id(review_id):
    if type(review_id) is not int or review_id < 1:
        raise ValueError("review_id must be a positive integer.")


def _validate_content(rating, title, text, review_date, recommended):
    if type(rating) is not int or not 1 <= rating <= 5:
        raise ValueError("rating must be an integer from 1 to 5.")
    if title is not None and (not isinstance(title, str) or len(title) > 200):
        raise ValueError("Review title must be at most 200 characters.")
    if text is not None and (
        not isinstance(text, str) or len(text.encode("utf-8")) > 65535
    ):
        raise ValueError("The comment must fit a MySQL TEXT column.")
    if review_date is not None and (
        type(review_date) is not date or review_date.year < 1000 or review_date > date.today()
    ):
        raise ValueError("Choose a valid review date up to today.")
    if recommended is not None and type(recommended) is not bool:
        raise ValueError("Recommendation must be a boolean.")


def create_review(
    cursor, book_id, reviewer_name, rating, review_title=None, review_text=None,
    *, review_date=None, is_recommended=None
):
    """Insert a review and return its generated ID."""
    book_id = _required_text(book_id, "Book ID", 32)
    reviewer_name = _required_text(reviewer_name, "Reviewer name", 100)
    _validate_content(rating, review_title, review_text, review_date, is_recommended)
    cursor.execute(
        """INSERT INTO Reviews
               (book_id, reviewer_name, rating, review_title, `comment`,
                review_date, is_recommended)
           VALUES (%s, %s, %s, %s, %s, COALESCE(%s, CURRENT_DATE), %s)""",
        (book_id, reviewer_name, rating, review_title, review_text,
         review_date, is_recommended),
    )
    return cursor.lastrowid


def get_review(cursor, review_id):
    _validate_id(review_id)
    cursor.execute(_SELECT + " WHERE r.review_id = %s", (review_id,))
    return cursor.fetchone()


def list_reviews(cursor, book_id=None):
    """The original unpaged helper for Python callers."""
    if book_id is None:
        cursor.execute(_SELECT + " ORDER BY r.review_id DESC")
    else:
        book_id = _required_text(book_id, "Book ID", 32)
        cursor.execute(
            _SELECT + " WHERE r.book_id = %s ORDER BY r.rating DESC, r.review_id DESC",
            (book_id,),
        )
    return cursor.fetchall()


def review_page(cursor, *, book_id, search, recommended, page, size=10):
    """Use the same filters for the summary and the current page."""
    clauses, params = [], []
    if book_id:
        clauses.append("r.book_id = %s")
        params.append(_required_text(book_id, "Book ID", 32))
    if recommended:
        clauses.append("r.is_recommended = 1")
    if search:
        # Treat wildcard characters in the search box as literal text.
        term = search.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        clauses.append("""(b.title LIKE %s ESCAPE '!' OR r.reviewer_name LIKE %s ESCAPE '!'
                      OR r.review_title LIKE %s ESCAPE '!' OR r.`comment` LIKE %s ESCAPE '!')""")
        params.extend([f"%{term}%"] * 4)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    cursor.execute(
        """SELECT COUNT(*) AS total, COUNT(DISTINCT r.book_id) AS books,
                  ROUND(AVG(r.rating), 1) AS average""" + _JOIN + where, tuple(params)
    )
    summary = cursor.fetchone()
    pages = max(1, (summary["total"] + size - 1) // size)
    page = min(max(1, page), pages)
    cursor.execute(
        _SELECT + where + " ORDER BY r.review_date DESC, r.review_id DESC LIMIT %s OFFSET %s",
        (*params, size, (page - 1) * size),
    )
    return cursor.fetchall(), summary, page, pages


def update_review(
    cursor, review_id, *, rating, review_title, review_text, reviewer_name=None,
    review_date=None, is_recommended=None, revision=None
):
    """The trigger advances revision even when the submitted values are unchanged."""
    _validate_id(review_id)
    _validate_content(rating, review_title, review_text, review_date, is_recommended)
    if reviewer_name is not None:
        reviewer_name = _required_text(reviewer_name, "Reviewer name", 100)
    cursor.execute(
        """UPDATE Reviews SET rating = %s, review_title = %s, `comment` = %s,
                  reviewer_name = COALESCE(%s, reviewer_name),
                  review_date = COALESCE(%s, review_date),
                  is_recommended = COALESCE(%s, is_recommended)
           WHERE review_id = %s AND revision = COALESCE(%s, revision)""",
        (rating, review_title, review_text, reviewer_name, review_date,
         is_recommended, review_id, revision),
    )
    if not cursor.rowcount:
        return None
    return get_review(cursor, review_id)


def delete_review(cursor, review_id, *, revision=None):
    _validate_id(review_id)
    cursor.execute(
        "DELETE FROM Reviews WHERE review_id = %s AND revision = COALESCE(%s, revision)",
        (review_id, revision),
    )
    return cursor.rowcount == 1
