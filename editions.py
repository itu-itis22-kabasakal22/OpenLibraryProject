from publishers import read, write


# CREATE
def add_edition(edition_id, book_id, publisher_id, title, publish_year,
                isbn, page_count, language, format):
    write("""INSERT INTO editions
             (edition_id, book_id, publisher_id, title, publish_year,
              isbn, page_count, language, format)
             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
          (edition_id, book_id, publisher_id, title, publish_year,
           isbn, page_count, language, format))


# READ (JOIN: ID yerine kitap ve yayınevi adı da gelsin)
def get_all_editions():
    return read("""SELECT e.*, b.title AS book_title, p.name AS publisher_name
                   FROM editions e
                   JOIN books b ON e.book_id = b.book_id
                   LEFT JOIN publishers p ON e.publisher_id = p.publisher_id
                   ORDER BY e.title""")


def get_edition_by_id(edition_id):
    rows = read("SELECT * FROM editions WHERE edition_id = %s", (edition_id,))
    return rows[0] if rows else None


# Formdaki kitap listesi için
def get_all_books():
    return read("SELECT book_id, title FROM books ORDER BY title")


# UPDATE
def update_edition(edition_id, book_id, publisher_id, title, publish_year,
                   isbn, page_count, language, format):
    write("""UPDATE editions
             SET book_id=%s, publisher_id=%s, title=%s, publish_year=%s,
                 isbn=%s, page_count=%s, language=%s, format=%s
             WHERE edition_id=%s""",
          (book_id, publisher_id, title, publish_year,
           isbn, page_count, language, format, edition_id))


# DELETE
def delete_edition(edition_id):
    write("DELETE FROM editions WHERE edition_id = %s", (edition_id,))
