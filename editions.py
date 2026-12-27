# Owner: Bora Bayram (820220318)
"""CRUD queries for the Editions table."""

from publishers import read, write


# CREATE
def add_edition(edition_id, book_id, publisher_id, title, publish_year,
                isbn, page_count, language, format):
    if not edition_id or not str(edition_id).strip():
        raise ValueError("Edition ID is required.")
    if not book_id or not str(book_id).strip():
        raise ValueError("A book must be selected.")
    if not title or not str(title).strip():
        raise ValueError("Edition title is required.")
    return write(
        """INSERT INTO editions
           (edition_id, book_id, publisher_id, title, publish_year,
            isbn, page_count, language, format)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (str(edition_id).strip(), str(book_id).strip(), publisher_id,
         str(title).strip(), publish_year, isbn, page_count, language, format),
    )


# READ: include related book and publisher names for the UI.
def get_all_editions(search_term=None):
    base_query = """SELECT e.*, b.title AS book_title,
                           p.name AS publisher_name
                    FROM editions AS e
                    INNER JOIN Books AS b ON e.book_id = b.book_id
                    LEFT JOIN publishers AS p ON e.publisher_id = p.publisher_id"""
    if search_term and search_term.strip():
        term = f"%{search_term.strip()}%"
        return read(
            base_query + """
                    WHERE e.title LIKE %s OR b.title LIKE %s
                       OR p.name LIKE %s OR e.isbn LIKE %s
                    ORDER BY e.title, e.edition_id""",
            (term, term, term, term),
        )
    return read(base_query + " ORDER BY e.title, e.edition_id")


def get_edition_by_id(edition_id):
    rows = read(
        "SELECT * FROM editions WHERE edition_id = %s",
        (edition_id,),
    )
    return rows[0] if rows else None


# The form uses this list to populate its Book dropdown.
def get_all_books():
    return read("SELECT book_id, title FROM Books ORDER BY title")


# UPDATE
def update_edition(edition_id, book_id, publisher_id, title, publish_year,
                   isbn, page_count, language, format):
    if not book_id or not str(book_id).strip():
        raise ValueError("A book must be selected.")
    if not title or not str(title).strip():
        raise ValueError("Edition title is required.")
    return write(
        """UPDATE editions
           SET book_id=%s, publisher_id=%s, title=%s, publish_year=%s,
               isbn=%s, page_count=%s, language=%s, format=%s
           WHERE edition_id=%s""",
        (str(book_id).strip(), publisher_id, str(title).strip(),
         publish_year, isbn, page_count, language, format, edition_id),
    )


# DELETE
def delete_edition(edition_id):
    return write(
        "DELETE FROM editions WHERE edition_id = %s",
        (edition_id,),
    )
