import mysql.connector
from config import DB_PASSWORD


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=DB_PASSWORD,
        database="openlibrary_db"
    )