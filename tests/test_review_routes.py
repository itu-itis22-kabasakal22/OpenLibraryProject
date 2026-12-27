import os
from uuid import uuid4

import pytest

from app import app, select_all, execute_write

book_id = os.getenv("REVIEWS_TEST_BOOK_ID")
pytestmark = pytest.mark.skipif(not book_id, reason="Use the isolated MySQL trial")


def test_review_ui():
    client = app.test_client()
    name = "Demo " + uuid4().hex
    form = dict(book_id=book_id, reviewer_name=name, rating="4",
                review_title="Trial", review_text="İyi bir kitap.")
    try:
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
        assert client.post(f"/reviews/update/{rid}", data={"rating": "0"}).status_code == 400
        assert client.get(f"/reviews/delete/{rid}").status_code == 405
        assert client.post(f"/reviews/delete/{rid}").status_code == 302
        assert client.get(f"/reviews/edit/{rid}").status_code == 404
        assert client.post(f"/reviews/delete/{rid}").status_code == 404
        assert name not in client.get("/reviews").text
    finally:
        execute_write("DELETE FROM Reviews WHERE reviewer_name=%s", (name,))


@pytest.mark.parametrize("invalid", [{"book_id": "missing_book"}, {"rating": "6"}, {"reviewer_name": " "}])
def test_invalid_review(invalid):
    form = dict(book_id=book_id, reviewer_name="Test", rating="4")
    form.update(invalid)
    response = app.test_client().post("/reviews/add", data=form)
    assert response.status_code == 400
    assert 'role="alert"' in response.text
