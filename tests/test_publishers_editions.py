# Owner: Bora Bayram (820220318)
"""DB-free smoke tests for the Publishers and Editions HTML pages."""

from unittest.mock import patch

from app import app


def test_publishers_page_renders():
    with patch("app.get_all_publishers", return_value=[]):
        response = app.test_client().get("/publishers")
    assert response.status_code == 200
    assert b"Publishers List" in response.data


def test_publishers_search_passes_filter():
    with patch("app.get_all_publishers", return_value=[]) as mocked:
        response = app.test_client().get("/publishers?q=Penguin")
    assert response.status_code == 200
    mocked.assert_called_once_with("Penguin")


def test_add_publisher_route_uses_form_values():
    with patch("app.add_publisher") as add, patch("app.get_all_publishers", return_value=[]):
        response = app.test_client().post(
            "/publishers/add",
            data={
                "name": "Test Publisher",
                "country": "Turkey",
                "city": "Istanbul",
                "website": "",
                "description": "",
                "founded_year": "2000",
            },
        )
    assert response.status_code == 302
    add.assert_called_once_with("Test Publisher", "Turkey", "Istanbul", None, None, 2000)


def test_editions_page_renders_join_columns():
    with patch("app.get_all_editions", return_value=[]), \
         patch("app.get_all_books", return_value=[]), \
         patch("app.get_all_publishers", return_value=[]):
        response = app.test_client().get("/editions")
    assert response.status_code == 200
    assert b"Editions List" in response.data


def test_editions_search_passes_filter():
    with patch("app.get_all_editions", return_value=[]) as editions, \
         patch("app.get_all_books", return_value=[]), \
         patch("app.get_all_publishers", return_value=[]):
        response = app.test_client().get("/editions?q=History")
    assert response.status_code == 200
    editions.assert_called_once_with("History")


def test_add_edition_route_uses_form_values():
    with patch("app.add_edition") as add, \
         patch("app.get_all_editions", return_value=[]), \
         patch("app.get_all_books", return_value=[]), \
         patch("app.get_all_publishers", return_value=[]):
        response = app.test_client().post(
            "/editions/add",
            data={
                "edition_id": "OLTESTM",
                "book_id": "OLTESTW",
                "publisher_id": "",
                "title": "Test Edition",
                "publish_year": "2020",
                "isbn": "1234567890",
                "page_count": "250",
                "language": "eng",
                "format": "Paperback",
            },
        )
    assert response.status_code == 302
    add.assert_called_once_with(
        "OLTESTM", "OLTESTW", None, "Test Edition", 2020,
        "1234567890", 250, "eng", "Paperback",
    )


def test_invalid_edition_form_does_not_call_create():
    with patch("app.add_edition") as add:
        response = app.test_client().post(
            "/editions/add",
            data={"edition_id": "OLTESTM", "book_id": "", "title": ""},
        )
    assert response.status_code == 302
    add.assert_not_called()
