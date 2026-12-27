"""SQL for the original Reviews schema. Arda Uruş | 820230318.

Used only by the existing web forms until the database is upgraded.
"""
from reviews import _required_text, _validate_content, _validate_id

_SELECT = """SELECT review_id, book_id, reviewer_name, rating,
                    review_title, review_text, created_at
             FROM Reviews"""


def create_review(
    cursor, book_id, reviewer_name, rating, review_title=None, review_text=None
):
    """Insert a review and return its generated ID."""
    book_id = _required_text(book_id, "book_id", 32)
    reviewer_name = _required_text(reviewer_name, "reviewer_name", 100)
    _validate_content(rating, review_title, review_text, None, None)
    cursor.execute(
        """INSERT INTO Reviews (book_id, reviewer_name, rating, review_title, review_text)
           VALUES (%s, %s, %s, %s, %s)""",
        (book_id, reviewer_name, rating, review_title, review_text),
    )
    return cursor.lastrowid


def get_review(cursor, review_id):
    """Return one review or None if the ID is missing."""
    _validate_id(review_id)
    cursor.execute(_SELECT + " WHERE review_id = %s", (review_id,))
    return cursor.fetchone()


def list_reviews(cursor, book_id=None):
    """List newest first, or highest rated first for a single book."""
    if book_id is None:
        cursor.execute(_SELECT + " ORDER BY review_id DESC")
    else:
        book_id = _required_text(book_id, "book_id", 32)
        cursor.execute(
            _SELECT + " WHERE book_id = %s ORDER BY rating DESC, review_id DESC",
            (book_id,),
        )
    return cursor.fetchall()


def update_review(cursor, review_id, *, rating, review_title, review_text):
    """Replace the rating, title and text without changing the book or reviewer."""
    _validate_id(review_id)
    _validate_content(rating, review_title, review_text, None, None)
    cursor.execute(
        """UPDATE Reviews SET rating = %s, review_title = %s, review_text = %s
           WHERE review_id = %s""",
        (rating, review_title, review_text, review_id),
    )
    # MySQL also reports zero changed rows when the values are identical.
    return get_review(cursor, review_id)


def delete_review(cursor, review_id):
    """Return True only when a review was removed."""
    _validate_id(review_id)
    cursor.execute("DELETE FROM Reviews WHERE review_id = %s", (review_id,))
    return cursor.rowcount == 1
