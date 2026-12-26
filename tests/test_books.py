# Mehmet Zeytin - 820240722
from unittest.mock import Mock

import mysql.connector
import pytest
from flask import Flask

from books import create_books_blueprint, parse_year, validate_book_id


def test_parse_year():
    assert parse_year("") is None
    assert parse_year("0001") == 1
    assert parse_year("2026") == 2026
    assert parse_year("9999") == 9999
    for value in ("0", "0000", "10000", "00001", "-1", "20a4", "²", "２０２６"):
        with pytest.raises(ValueError):
            parse_year(value)


def test_book_id_rules():
    validate_book_id("DEMO-Book_01")
    validate_book_id("A" * 32)
    for value in ("", "ADD", "x/y", "a b", "ç", "A" * 33):
        with pytest.raises(ValueError):
            validate_book_id(value)


@pytest.fixture
def library():
    app = Flask("app")
    read = Mock(return_value=[])
    write = Mock(return_value=(0, 1))
    app.register_blueprint(create_books_blueprint(read, write))
    app.testing = True
    return app.test_client(), read, write


def test_filters(library):
    client, read, _ = library
    response = client.get("/books", query_string={"q": "Tom's", "language": "English", "year": "1999"})
    assert response.status_code == 200
    sql, params = read.call_args_list[0].args
    assert "LEFT JOIN" in sql and "Tom's" not in sql
    assert params == ("%Tom's%", "English", 1999)


def test_old_categories_schema(library):
    client, read, _ = library
    read.side_effect = [mysql.connector.Error(errno=1054),
                        [{"category_id": 1, "category_name": "History"}]]
    response = client.get("/books/add")
    assert response.status_code == 200
    assert b"History" in response.data
    assert "c.category_name" in read.call_args.args[0]


def test_category_with_other_filters(library):
    client, read, _ = library
    read.side_effect = [[], [], [{"category_id": 7, "category_name": "Adventure"}]]
    response = client.get("/books?q=Island&language=English&year=2018&category_id=7")
    sql, params = read.call_args_list[0].args
    assert "AllBookCategories" in sql
    assert params == ("%Island%", "English", 2018, 7)
    assert 'value="7" selected>Adventure' in response.text


@pytest.mark.parametrize("category", ["0", "-1", "2147483648", "abc"])
def test_invalid_category_filter(library, category):
    client, _, _ = library
    assert client.get("/books", query_string={"category_id": category}).status_code == 400


def test_book_details(library):
    client, read, _ = library
    book = {"book_id": "OL1W", "title": "Test"}
    read.side_effect = [
        [book], [], [{"review_count": 2, "average_rating": 4.5}],
        [{"edition_id": "ED1", "title": "First edition", "publisher_name": "Island Press"}],
    ]
    page = client.get("/books/OL1W").text
    assert "4.5 / 5" in page and "Reviews</dt><dd>2" in page
    assert "Editions</dt><dd>1" in page and "Island Press" in page
    assert all(call.args[1] == ("OL1W",) for call in read.call_args_list[-2:])


def test_no_reviews_or_editions(library):
    client, read, _ = library
    read.side_effect = [
        [{"book_id": "OL1W", "title": "Test"}], [],
        [{"review_count": 0, "average_rating": None}], [],
    ]
    page = client.get("/books/OL1W").text
    assert "Not rated yet" in page and "Reviews</dt><dd>0" in page
    assert "Editions</dt><dd>0" in page and "View editions" not in page


def test_invalid_year_filter(library):
    client, read, _ = library
    response = client.get("/books?year=abcd")
    assert response.status_code == 400
    assert b"Enter a year" in response.data


def test_missing_book(library):
    client, _, write = library
    assert client.get("/books/missing").status_code == 404
    assert client.post("/books/update/missing", data={"title": "Test"}).status_code == 404
    write.assert_not_called()


@pytest.mark.parametrize("changes", [{"title": "  "}, {"book_id": "x/y"},
                                     {"publish_year": "abc"}, {"cover_url": "invalid"},
                                     {"primary_category_id": "abc"}])
def test_invalid_book(library, changes):
    client, _, write = library
    data = {"book_id": "OL1W", "title": "Test", **changes}
    assert client.post("/books/add", data=data).status_code == 400
    write.assert_not_called()


def test_add(library):
    client, _, write = library
    response = client.post("/books/add", data={"book_id": "OL1W", "title": " Test "})
    assert response.location == "/books/OL1W"
    assert write.call_args.args[1] == ("OL1W", None, "Test", None, None, None, None)


def test_edit_keeps_id(library):
    client, read, write = library
    read.return_value = [{"book_id": "OL1W", "title": "Test"}]
    write.return_value = (0, 0)
    response = client.post("/books/update/OL1W", data={"book_id": "other", "title": "Test"})
    assert response.location == "/books/OL1W"
    assert write.call_args.args[1][-1] == "OL1W"


@pytest.mark.parametrize("code", [1062, 1452])
def test_insert_conflict(library, code):
    client, _, write = library
    write.side_effect = mysql.connector.Error(errno=code)
    response = client.post("/books/add", data={"book_id": "OL1W", "title": "Test"})
    assert response.status_code == 409


def test_delete(library):
    client, read, write = library
    assert client.get("/books/delete/OL1W").status_code == 405
    assert client.post("/books/delete/OL1W").location == "/books"
    write.return_value = (0, 0)
    assert client.post("/books/delete/OL1W").status_code == 404
    read.return_value = [{"book_id": "OL1W", "title": "Test"}]
    write.side_effect = mysql.connector.Error(errno=1451)
    assert client.post("/books/delete/OL1W").status_code == 409
