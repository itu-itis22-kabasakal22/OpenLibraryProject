from database import get_connection


# SELECT sorguları için
def read(query, values=()):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(query, values)
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


# INSERT, UPDATE, DELETE sorguları için
def write(query, values):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(query, values)
        connection.commit()
    finally:
        cursor.close()
        connection.close()


# CREATE
def add_publisher(name, country, city, website, description, founded_year):
    write("""INSERT INTO publishers
             (name, country, city, website, description, founded_year)
             VALUES (%s, %s, %s, %s, %s, %s)""",
          (name, country, city, website, description, founded_year))


# READ
def get_all_publishers():
    return read("SELECT * FROM publishers ORDER BY name")


def get_publisher_by_id(publisher_id):
    rows = read("SELECT * FROM publishers WHERE publisher_id = %s", (publisher_id,))
    return rows[0] if rows else None


# UPDATE
def update_publisher(publisher_id, name, country, city, website, description, founded_year):
    write("""UPDATE publishers
             SET name=%s, country=%s, city=%s, website=%s, description=%s, founded_year=%s
             WHERE publisher_id=%s""",
          (name, country, city, website, description, founded_year, publisher_id))


# DELETE
def delete_publisher(publisher_id):
    write("DELETE FROM publishers WHERE publisher_id = %s", (publisher_id,))
