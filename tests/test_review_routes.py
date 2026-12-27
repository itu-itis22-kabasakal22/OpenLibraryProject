"""Mehmet Zeytin's team smoke tests adapted for the Reviews forms by Arda Uruş, 820230318."""
import os
from datetime import date
from uuid import uuid4

import pytest

from app import app, select_all, execute_write

book_id = os.getenv("REVIEWS_TEST_BOOK_ID")
pytestmark = pytest.mark.skipif(not book_id, reason="Use the isolated MySQL trial")


@pytest.fixture(scope="module")
def legacy():
    return bool(select_all("SHOW COLUMNS FROM Reviews WHERE Field = 'review_text'"))


def new_form(client, name, legacy):
    assert client.get("/reviews" if legacy else "/reviews/new").status_code == 200
    with client.session_transaction() as session:
        token = session["reviews_token"]
    return dict(book_id=book_id, reviewer_name=name, rating="4", csrf_token=token,
                review_title="Trial", comment="İyi bir kitap.", review_date=date.today().isoformat())


def check_legacy_forms(client, form):
    name = form["reviewer_name"]
    form["review_text"] = form.pop("comment")
    assert client.post("/reviews/add", data=form).status_code == 302
    row = select_all("SELECT * FROM Reviews WHERE reviewer_name=%s", (name,))[0]
    rid = row["review_id"]
    assert name in client.get("/reviews", query_string={"book_id": book_id}).text
    assert "İyi bir kitap." in client.get(f"/reviews/edit/{rid}").text
    changes = dict(form, rating="5", review_text="Updated", reviewer_name="Changed", book_id="other")
    for _ in range(2):
        assert client.post(f"/reviews/update/{rid}", data=changes).status_code == 302
    updated = select_all("SELECT * FROM Reviews WHERE review_id=%s", (rid,))[0]
    assert (updated["rating"], updated["review_text"]) == (5, "Updated")
    assert (updated["reviewer_name"], updated["book_id"]) == (name, book_id)
    assert client.post(f"/reviews/update/{rid}", data=dict(form, rating="0")).status_code == 400
    assert client.get(f"/reviews/delete/{rid}").status_code == 405
    assert client.post(f"/reviews/delete/{rid}", data=form).status_code == 302
    assert client.get(f"/reviews/edit/{rid}").status_code == 404
    assert client.post(f"/reviews/delete/{rid}", data=form).status_code == 404
    assert name not in client.get("/reviews").text


def test_review_ui(legacy):
    client = app.test_client()
    name = "Demo " + uuid4().hex
    form = new_form(client, name, legacy)
    try:
        if legacy:
            check_legacy_forms(client, form)
            return
        assert client.post("/reviews/new", data=form).status_code == 303
        row = select_all("SELECT * FROM Reviews WHERE reviewer_name=%s", (name,))[0]
        rid = row["review_id"]
        edit = f"/reviews/{rid}/edit"
        delete = f"/reviews/{rid}/delete"
        assert f'<div class="byline">{name}<' in client.get("/reviews", query_string={"book_id": book_id, "q": name}).text
        assert "İyi bir kitap." in client.get(edit).text
        changes = dict(form, rating="5", comment="Updated", book_id="other", revision="1")
        assert client.post(edit, data=changes).status_code == 303
        assert client.post(edit, data=changes).status_code == 409
        updated = select_all("SELECT * FROM Reviews WHERE review_id=%s", (rid,))[0]
        assert (updated["rating"], updated["comment"], updated["revision"]) == (5, "Updated", 2)
        assert (updated["reviewer_name"], updated["book_id"]) == (name, book_id)
        assert client.post(edit, data=dict(changes, rating="0", revision="2")).status_code == 400
        assert client.get(delete).status_code == 200
        assert client.post(delete, data=changes).status_code == 409
        assert client.post(delete, data=dict(changes, revision="2")).status_code == 303
        assert client.get(edit).status_code == 404
        assert client.post(delete, data=changes).status_code == 404
        assert "No matching reviews" in client.get("/reviews", query_string={"q": name}).text
        assert not select_all("SELECT review_id FROM Reviews WHERE review_id=%s", (rid,))
    finally:
        execute_write("DELETE FROM Reviews WHERE reviewer_name=%s", (name,))


@pytest.mark.parametrize("invalid", [{"book_id": "missing_book"}, {"rating": "6"}, {"reviewer_name": " "}])
def test_invalid_review(invalid, legacy):
    client = app.test_client()
    form = new_form(client, "Test", legacy)
    form.update(invalid)
    response = client.post("/reviews/add" if legacy else "/reviews/new", data=form)
    assert response.status_code == 400
    assert 'role="alert"' in response.text
