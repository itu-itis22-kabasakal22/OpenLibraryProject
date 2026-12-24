# File owner: Arda Kabasakal
"""Flask API tests without a real database."""

from unittest.mock import patch
from app import app, parse_category


def test_parse_category():
    result = parse_category({
        "name": " History ",
        "age_group": "Adult",
        "is_fiction": False,
        "shelf_code": "HIS"
    })

    assert result == (
        "History", None, "Adult", False, "HIS"
    )


def test_create_rejects_empty_name():
    with app.test_client() as client:
        response = client.post(
            "/categories",
            json={"name": "  "}
        )

    assert response.status_code == 400


def test_invalid_is_fiction():
    with app.test_client() as client:
        response = client.post(
            "/categories",
            json={"name": "History", "is_fiction": "yes"}
        )

    assert response.status_code == 400


def test_search_uses_parameterized_query():
    with patch("app.select_all", return_value=[]) as mocked:
        with app.test_client() as client:
            response = client.get("/categories?q=History")

    assert response.status_code == 200
    assert mocked.call_args.args[1] == ("%History%",)


def test_create_category():
    category = {
        "category_id": 5,
        "name": "Math",
        "description": "Mathematics",
        "age_group": "Adult",
        "is_fiction": False,
        "shelf_code": "MAT"
    }

    with patch("app.execute_write", return_value=(5, 1)) as mocked:
        with patch("app.get_category", return_value=category):
            with app.test_client() as client:
                response = client.post(
                    "/categories",
                    json={
                        "name": "Math",
                        "description": "Mathematics",
                        "age_group": "Adult",
                        "is_fiction": False,
                        "shelf_code": "MAT"
                    }
                )

    assert response.status_code == 201
    assert response.json == category
    assert mocked.call_args.args[1] == (
        "Math", "Mathematics", "Adult", False, "MAT"
    )


def test_update_category():
    category = {
        "category_id": 1,
        "name": "History",
        "description": "History books",
        "age_group": "Adult",
        "is_fiction": False,
        "shelf_code": "HIS"
    }

    with patch("app.get_category", return_value=category):
        with patch("app.execute_write") as mocked:
            with app.test_client() as client:
                response = client.put(
                    "/categories/1",
                    json={
                        "name": "History",
                        "description": "History books",
                        "age_group": "Adult",
                        "is_fiction": False,
                        "shelf_code": "HIS"
                    }
                )

    assert response.status_code == 200
    assert mocked.call_args.args[1] == (
        "History", "History books", "Adult",
        False, "HIS", 1
    )


def test_book_links():
    with patch("app.get_category", return_value={"category_id": 1}):
        with patch("app.select_all", return_value=[{"book_id": "OL1W"}]):
            with app.test_client() as client:
                response = client.get("/categories/1/books")

    assert response.status_code == 200
    assert response.json["book_ids"] == ["OL1W"]


def test_categories_ui():
    with app.test_client() as client:
        response = client.get("/categories/ui")

    assert response.status_code == 200
    assert b"Category Management" in response.data
    assert b'id="category-form"' in response.data
    assert b'id="category-list"' in response.data

