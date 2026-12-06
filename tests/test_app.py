"""DB-free Flask smoke tests (SQL integration tested separately)."""
from unittest.mock import patch

from app import app, parse_category


def test_parse_category():
    assert parse_category({"category_name": " History "}) == ("History", None)


def test_create_rejects_empty_name():
    with app.test_client() as client:
        response = client.post("/categories", json={"category_name": "  "})
    assert response.status_code == 400


def test_search_uses_parameterized_query():
    with patch("app.select_all", return_value=[]) as mocked:
        with app.test_client() as client:
            response = client.get("/categories?q=History")
    assert response.status_code == 200
    assert mocked.call_args.args[1] == ("%History%",)


def test_create_category():
    with patch("app.execute_write", return_value=(5, 1)) as mocked:
        with app.test_client() as client:
            response = client.post(
                "/categories",
                json={"category_name": "Math", "description": "Mathematics"},
            )
    assert response.status_code == 201
    assert response.json["category_id"] == 5
    assert mocked.call_args.args[1] == ("Math", "Mathematics")


def test_book_links():
    with patch("app.get_category", return_value={"category_id": 1}):
        with patch("app.select_all", return_value=[{"book_id": "OL1W"}]):
            with app.test_client() as client:
                response = client.get("/categories/1/books")
    assert response.status_code == 200
    assert response.json["book_ids"] == ["OL1W"]
