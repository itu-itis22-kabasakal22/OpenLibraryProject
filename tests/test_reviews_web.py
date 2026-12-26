"""Arda Uruş | 820230318 | Reviews form and transaction tests."""
from unittest.mock import MagicMock, patch

import mysql.connector
import pytest

from app import app

FORM = {
    "csrf_token": "test-token", "book_id": "OL1W", "reviewer_name": "Ada",
    "rating": "4", "review_date": "2020-01-01", "comment": "A reader's note.",
}


@pytest.fixture
def client():
    with app.test_client() as web:
        with web.session_transaction() as session:
            session["reviews_token"] = FORM["csrf_token"]
        yield web


@pytest.fixture
def db():
    connection = MagicMock()
    connection.__enter__.return_value = connection
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = [{"book_id": "OL1W", "title": "Book"}]
    cursor.fetchone.return_value = {
        "review_id": 1, "book_id": "OL1W", "book_title": "Book", "revision": 1,
        "review_text": "Great", "rating": 4, "reviewer_name": "Ada",
    }
    cursor.rowcount = 1
    with patch("app.mysql.connector.connect", return_value=connection):
        yield connection, cursor


@pytest.mark.parametrize("url", ["/reviews/new", "/reviews/1/edit"])
@pytest.mark.parametrize("bad", ["0", "6", "3.5", "1e0", "true", "", ["1", "5"]])
def test_reject_invalid_score(client, db, url, bad):
    connection, cursor = db
    result = client.post(url, data={**FORM, "rating": bad, "revision": "1"})
    assert result.status_code == 400
    assert b"whole number" in result.data
    connection.rollback.assert_called_once()
    assert all("SELECT" in call.args[0] for call in cursor.execute.call_args_list)
    connection.commit.assert_not_called()


def test_delete_requires_confirmation_and_csrf(client, db):
    connection, cursor = db
    result = client.get("/reviews/1/delete")
    assert result.status_code == 200 and b"Delete review?" in result.data
    assert client.post("/reviews/1/delete", data={"revision": "1"}).status_code == 400
    assert all("SELECT" in call.args[0] for call in cursor.execute.call_args_list)
    connection.commit.assert_not_called()


@pytest.mark.parametrize("url", ["/reviews/1/edit", "/reviews/1/delete"])
def test_stale_form_is_not_saved(url, client, db):
    connection, cursor = db
    cursor.rowcount = 0
    result = client.post(url, data={**FORM, "revision": "1"})
    assert result.status_code == 409
    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()


def test_rollback_on_fk_failure(client, db):
    connection, cursor = db
    cursor.execute.side_effect = [None, mysql.connector.IntegrityError(errno=1452)]
    assert client.post("/reviews/new", data=FORM).status_code == 409
    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()


def test_successful_post_redirects_and_keeps_filter(client, db):
    connection, cursor = db
    response = client.post("/reviews/new?book_id=OL1W", data=FORM)
    assert response.status_code == 303 and response.location == "/reviews?book_id=OL1W"
    assert cursor.execute.call_args.args[1][2] == 4
    connection.commit.assert_called_once()
