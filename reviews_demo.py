"""Local Reviews demo for the integrated app. Arda Uruş | 820230318.

Use only a separate localhost database. Never run the upgrade on a shared DB.
"""
import os
import re
from datetime import date, timedelta
from getpass import getpass
from pathlib import Path

import mysql.connector

from reviews import create_review

ROOT = Path(__file__).resolve().parent
DEMO = "openlibrary_team_reviews_demo"


def scripts():
    # Use the same files as the team setup, including the two category views.
    for name in ("schema", "books_schema", "bookcategories_books_fk", "schema_bora",
                 "categories_advanced", "books_sample", "reviews_schema",
                 "reviews_book_fk", "reviews_report"):
        sql = (ROOT / "database" / f"{name}.sql").read_text(encoding="utf-8")
        if name == "categories_advanced":
            # The rest of this file contains admin-only DROP and DELIMITER commands.
            sql = sql.partition("DROP PROCEDURE")[0]
        yield sql


def setup_statements():
    # Only handle the simple setup scripts above. Stop before creating a DB
    # if a future schema adds a different database or destructive statements.
    for source in scripts():
        sql = re.sub(r"(?m)^\s*--[^\n]*", "", source)
        for part in sql.split(";"):
            stmt = part.strip()
            if not stmt or stmt.upper() in (
                "USE OPENLIBRARY_DB", "CREATE DATABASE IF NOT EXISTS OPENLIBRARY_DB"
            ):
                continue
            if not stmt.upper().startswith((
                "CREATE OR REPLACE VIEW ", "ALTER TABLE BOOKCATEGORIES",
                "CREATE TABLE ", "CREATE TRIGGER ", "CREATE PROCEDURE ",
                "INSERT INTO BOOKS ", "ALTER TABLE REVIEWS", "CALL REVIEW_RATING_DISTRIBUTION(",
            )) or re.search(r"\bopenlibrary_db\b", stmt, re.I):
                raise SystemExit("Unexpected setup SQL. Review the demo scripts before retrying.")
            yield stmt


def seed_reviews(cur):
    """Examples for the first launch of the isolated demo only."""
    today = date.today()
    create_review(cur, "DEMO_BOOK_02", "Ada Demir", 3, "An ending that moved too fast",
                  "I followed the clues on the old map, but the final discovery needed another chapter.",
                  review_date=today - timedelta(days=4), is_recommended=False)
    create_review(cur, "DEMO_BOOK_03", "Deniz Kaya", 4, "Two tickets, one long conversation",
                  "The night train feels like a character of its own. I kept wondering who would get off first.",
                  review_date=today - timedelta(days=3), is_recommended=True)
    create_review(cur, "DEMO_BOOK_01", "Selin Aydın", 5, "A lighthouse full of secrets",
                  "The missing pages from the keeper’s log had me rethinking every conversation on the island.",
                  review_date=today - timedelta(days=2), is_recommended=True)


def prepare():
    os.environ["DB_HOST"] = "127.0.0.1"
    os.environ["DB_NAME"] = DEMO
    if "DB_PASSWORD" not in os.environ:
        os.environ["DB_PASSWORD"] = getpass("Local MySQL password: ")
    with mysql.connector.connect(
        host="127.0.0.1", port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"), password=os.environ["DB_PASSWORD"],
    ) as db, db.cursor() as cur:
        cur.execute("SELECT 1 FROM information_schema.schemata WHERE schema_name = %s", (DEMO,))
        if cur.fetchone():
            print(f"Reusing {DEMO}. No setup scripts were run.")
            return
        statements = list(setup_statements())
        cur.execute("CREATE DATABASE openlibrary_team_reviews_demo CHARACTER SET utf8mb4")
        cur.execute("USE openlibrary_team_reviews_demo")
        for statement in statements:
            cur.execute(statement)
            if cur.with_rows:
                cur.fetchall()
            while cur.nextset():
                if cur.with_rows:
                    cur.fetchall()
        seed_reviews(cur)
        db.commit()


if __name__ == "__main__":
    from app import app

    prepare()
    print("Open http://127.0.0.1:5000/reviews")
    app.run(host="127.0.0.1", debug=False, use_reloader=False)
