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


def test_publisher_edit_page_renders():
    with patch("app.get_publisher_by_id", return_value={"publisher_id": 1, "name": "Sample"}):
        response = app.test_client().get("/publishers/edit/1")
    assert response.status_code == 200
    assert b"Update Publisher" in response.data


def test_update_publisher_route_calls_update():
    with patch("app.update_publisher") as update:
        response = app.test_client().post(
            "/publishers/update/1",
            data={"name": "Updated", "founded_year": "2001"},
        )
    assert response.status_code == 302
    update.assert_called_once_with(1, "Updated", None, None, None, None, 2001)


def test_delete_publisher_route_calls_delete():
    with patch("app.delete_publisher") as delete:
        response = app.test_client().post("/publishers/delete/1")
    assert response.status_code == 302
    delete.assert_called_once_with(1)


def test_edition_edit_page_renders():
    with patch("app.get_edition_by_id", return_value={
        "edition_id": "OL1M", "book_id": "OL1W", "publisher_id": None,
        "title": "Sample Edition"
    }), patch("app.get_all_books", return_value=[]), patch("app.get_all_publishers", return_value=[]):
        response = app.test_client().get("/editions/edit/OL1M")
    assert response.status_code == 200
    assert b"Update Edition" in response.data


def test_update_edition_route_calls_update():
    with patch("app.update_edition") as update:
        response = app.test_client().post(
            "/editions/update/OL1M",
            data={
                "book_id": "OL1W", "publisher_id": "", "title": "Revised",
                "publish_year": "2021", "isbn": "", "page_count": "180",
                "language": "eng", "format": "Hardcover",
            },
        )
    assert response.status_code == 302
    update.assert_called_once_with(
        "OL1M", "OL1W", None, "Revised", 2021, None, 180, "eng", "Hardcover"
    )


def test_delete_edition_route_calls_delete():
    with patch("app.delete_edition") as delete:
        response = app.test_client().post("/editions/delete/OL1M")
    assert response.status_code == 302
    delete.assert_called_once_with("OL1M")

def test_publisher_edit_page_renders():
    with patch("app.get_publisher_by_id", return_value={"publisher_id": 1, "name": "Sample"}):
        response = app.test_client().get("/publishers/edit/1")
    assert response.status_code == 200
    assert b"Update Publisher" in response.data


def test_update_publisher_route_calls_update():
    with patch("app.update_publisher") as update:
        response = app.test_client().post(
            "/publishers/update/1",
            data={"name": "Updated", "founded_year": "2001"},
        )
    assert response.status_code == 302
    update.assert_called_once_with(1, "Updated", None, None, None, None, 2001)


def test_delete_publisher_route_calls_delete():
    with patch("app.delete_publisher") as delete:
        response = app.test_client().post("/publishers/delete/1")
    assert response.status_code == 302
    delete.assert_called_once_with(1)


def test_edition_edit_page_renders():
    with patch("app.get_edition_by_id", return_value={
        "edition_id": "OL1M", "book_id": "OL1W", "publisher_id": None,
        "title": "Sample Edition"
    }), patch("app.get_all_books", return_value=[]), patch("app.get_all_publishers", return_value=[]):
        response = app.test_client().get("/editions/edit/OL1M")
    assert response.status_code == 200
    assert b"Update Edition" in response.data


def test_update_edition_route_calls_update():
    with patch("app.update_edition") as update:
        response = app.test_client().post(
            "/editions/update/OL1M",
            data={
                "book_id": "OL1W", "publisher_id": "", "title": "Revised",
                "publish_year": "2021", "isbn": "", "page_count": "180",
                "language": "eng", "format": "Hardcover",
            },
        )
    assert response.status_code == 302
    update.assert_called_once_with(
        "OL1M", "OL1W", None, "Revised", 2021, None, 180, "eng", "Hardcover"
    )


def test_delete_edition_route_calls_delete():
    with patch("app.delete_edition") as delete:
        response = app.test_client().post("/editions/delete/OL1M")
    assert response.status_code == 302
    delete.assert_called_once_with("OL1M")

def test_shared_home_and_module_index_render():
    client = app.test_client()
    home = client.get("/")
    api = client.get("/api")
    assert home.status_code == 200
    assert b"Open Library Management System" in home.data
    assert api.status_code == 200
    assert api.json["modules"] == ["Categories", "Books", "Publishers", "Editions", "Reviews"]
