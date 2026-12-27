# Owner: Bora Bayram (820220318)
"""CRUD queries for the Publishers table."""

from database import get_connection


def read(query, values=()):
    """Run a parameterized SELECT and return rows as dictionaries."""
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, values)
        return cursor.fetchall()
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


def write(query, values=()):
    """Run a parameterized INSERT, UPDATE or DELETE and commit it."""
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(query, values)
        connection.commit()
        return cursor.lastrowid, cursor.rowcount
    except Exception:
        connection.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


# CREATE
def add_publisher(name, country=None, city=None, website=None,
                  description=None, founded_year=None):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Publisher name is required.")
    return write(
        """INSERT INTO publishers
           (name, country, city, website, description, founded_year)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (name.strip(), country, city, website, description, founded_year),
    )


# READ
def get_all_publishers(search_term=None):
    if search_term and search_term.strip():
        term = f"%{search_term.strip()}%"
        return read(
            """SELECT * FROM publishers
               WHERE name LIKE %s OR country LIKE %s OR city LIKE %s
               ORDER BY name, publisher_id""",
            (term, term, term),
        )
    return read("SELECT * FROM publishers ORDER BY name, publisher_id")


def get_publisher_by_id(publisher_id):
    rows = read(
        "SELECT * FROM publishers WHERE publisher_id = %s",
        (publisher_id,),
    )
    return rows[0] if rows else None


# UPDATE
def update_publisher(publisher_id, name, country=None, city=None,
                     website=None, description=None, founded_year=None):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Publisher name is required.")
    return write(
        """UPDATE publishers
           SET name=%s, country=%s, city=%s, website=%s,
               description=%s, founded_year=%s
           WHERE publisher_id=%s""",
        (name.strip(), country, city, website, description,
         founded_year, publisher_id),
    )


# DELETE
def delete_publisher(publisher_id):
    # Editions.publisher_id becomes NULL because of ON DELETE SET NULL.
    return write(
        "DELETE FROM publishers WHERE publisher_id = %s",
        (publisher_id,),
    )
