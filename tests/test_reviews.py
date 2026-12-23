"""Run the MySQL round trip by setting REVIEWS_TEST_BOOK_ID on a test database."""
import os
from unittest.mock import Mock

import pytest

from reviews import create_review, delete_review, get_review, list_reviews, update_review


@pytest.mark.parametrize("rating", [0, 6, 3.5, True, "4"])
def test_reject_invalid_rating_before_insert(rating):
    cursor = Mock()
    with pytest.raises(ValueError, match="rating"):
        create_review(cursor, "OL1W", "Ada", rating)
    cursor.execute.assert_not_called()


def test_insert_binds_values_and_returns_id():
    cursor = Mock(lastrowid=12)
    assert create_review(cursor, " OL1W ", " O'Neil ", 5) == 12
    sql, params = cursor.execute.call_args.args
    assert "O'Neil" not in sql
    assert params == ("OL1W", "O'Neil", 5, None, None)


def test_reject_invalid_id_before_delete():
    cursor = Mock()
    with pytest.raises(ValueError, match="review_id"):
        delete_review(cursor, True)
    cursor.execute.assert_not_called()


def test_mysql_review_round_trip():
    book_id = os.getenv("REVIEWS_TEST_BOOK_ID")
    if not book_id:
        pytest.skip("Set REVIEWS_TEST_BOOK_ID to an existing test book ID.")

    from app import connect

    with connect() as db, db.cursor(dictionary=True) as cursor:
        try:
            review_id = create_review(cursor, book_id, "O'Neil", 1)
            original = get_review(cursor, review_id)
            assert original["reviewer_name"] == "O'Neil"
            assert original["rating"] == 1
            assert original in list_reviews(cursor, book_id)

            changes = dict(rating=5, review_title="İkinci okuma", review_text="Güzel.")
            expected = {**original, **changes}
            assert update_review(cursor, review_id, **changes) == expected
            assert update_review(cursor, review_id, **changes) == expected

            assert delete_review(cursor, review_id)
            assert get_review(cursor, review_id) is None
            assert update_review(cursor, review_id, **changes) is None
            assert not delete_review(cursor, review_id)
        finally:
            db.rollback()
