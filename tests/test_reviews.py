"""Arda Uruş | 820230318 | Opt in to MySQL tests with REVIEWS_TEST_BOOK_ID."""
import os
from unittest.mock import Mock
from uuid import uuid4

import mysql.connector

import pytest

from reviews import create_review, delete_review, get_review, review_page, update_review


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
    assert params == ("OL1W", "O'Neil", 5, None, None, None, None)


def test_reject_invalid_id_before_delete():
    cursor = Mock()
    with pytest.raises(ValueError, match="review_id"):
        delete_review(cursor, True)
    cursor.execute.assert_not_called()


@pytest.fixture
def book_id():
    book_id = os.getenv("REVIEWS_TEST_BOOK_ID")
    if not book_id:
        pytest.skip("Set REVIEWS_TEST_BOOK_ID to an existing test book ID.")

    return book_id


def schema_helpers(cursor):
    import reviews
    import reviews_legacy
    cursor.execute("SELECT * FROM Reviews LIMIT 0")
    cursor.fetchall()
    return reviews_legacy if "review_text" in cursor.column_names else reviews


def test_mysql_review_round_trip(book_id):
    from app import connect

    with connect() as db, db.cursor(dictionary=True) as cursor:
        try:
            helpers = schema_helpers(cursor)
            review_id = helpers.create_review(cursor, book_id, "O'Neil", 1)
            original = helpers.get_review(cursor, review_id)
            assert original["reviewer_name"] == "O'Neil"
            assert original["rating"] == 1
            assert original in helpers.list_reviews(cursor, book_id)

            changes = dict(rating=5, review_title="İkinci okuma", review_text="Güzel.")
            if "revision" not in original:
                for _ in range(2):
                    assert helpers.update_review(cursor, review_id, **changes) == {**original, **changes}
                assert helpers.delete_review(cursor, review_id)
                assert helpers.get_review(cursor, review_id) is None
                return
            assert original["revision"] == 1
            cursor.execute("SELECT title FROM Books WHERE book_id = %s", (book_id,))
            assert original["book_title"] == cursor.fetchone()["title"]
            cursor.execute("SAVEPOINT first_rating")
            expected = {**original, **changes, "revision": 2}
            assert update_review(cursor, review_id, revision=1, **changes) == expected
            assert update_review(cursor, review_id, revision=1, **changes) is None
            assert not delete_review(cursor, review_id, revision=1)
            cursor.execute("ROLLBACK TO SAVEPOINT first_rating")
            assert get_review(cursor, review_id) == original

            assert delete_review(cursor, review_id)
            assert get_review(cursor, review_id) is None
            assert update_review(cursor, review_id, **changes) is None
            assert not delete_review(cursor, review_id)
        finally:
            db.rollback()


def test_mysql_enforces_fk_and_rating(book_id):
    from app import connect

    with connect() as db, db.cursor(dictionary=True) as cursor:
        try:
            with pytest.raises(mysql.connector.IntegrityError) as missing:
                schema_helpers(cursor).create_review(cursor, uuid4().hex, "Reader", 5)
            assert missing.value.errno == 1452
            for invalid in (0, 6):
                with pytest.raises(mysql.connector.Error) as out_of_range:
                    cursor.execute(
                        "INSERT INTO Reviews(book_id, reviewer_name, rating) VALUES (%s, %s, %s)",
                        (book_id, "Reader", invalid),
                    )
                assert out_of_range.value.errno == 3819
        finally:
            db.rollback()


def test_mysql_book_search_and_pagination(book_id):
    from app import connect

    with connect() as db, db.cursor(dictionary=True) as cursor:
        try:
            if schema_helpers(cursor).create_review is not create_review:
                pytest.skip("Search and pagination require the upgraded schema.")
            term = uuid4().hex
            first = create_review(cursor, book_id, term + "%_", 2, is_recommended=False)
            second = create_review(cursor, book_id, term + "xy", 5, is_recommended=True)
            rows, summary, page, pages = review_page(
                cursor, book_id=book_id, search=term, recommended=False, page=2, size=1,
            )
            assert (summary["total"], summary["books"], float(summary["average"])) == (2, 1, 3.5)
            assert (page, pages, rows[0]["review_id"]) == (2, 2, first)
            for search, recommended, expected in [(term + "%_", False, first), (term, True, second)]:
                rows, _, _, _ = review_page(
                    cursor, book_id=book_id, search=search, recommended=recommended, page=1,
                )
                assert [row["review_id"] for row in rows] == [expected]
        finally:
            db.rollback()
