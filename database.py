# Owner: Bora Bayram (820220318)
"""Shared MySQL connection for the Publishers and Editions module."""

import os

import mysql.connector
from dotenv import load_dotenv

# Load local .env values; never commit the actual .env file.
load_dotenv()


def get_connection():
    """Create a connection using environment variables."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "openlibrary_db"),
        charset="utf8mb4",
        use_unicode=True,
    )
