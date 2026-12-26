"""Local Reviews demo for a Git clone. Arda Uruş | 820230318.

Use only a separate localhost database. Never run the upgrade on a shared DB.
"""
import os
import re
import subprocess
from datetime import date, timedelta
from getpass import getpass
from pathlib import Path

import mysql.connector

from reviews import create_review

ROOT = Path(__file__).resolve().parent
DEMO = "openlibrary_reviews_demo"
# Exact SQL files from Mehmet Zeytin's Books commit d6fb600. Reading Git
# objects avoids switching branches or changing any files in the working tree.
BOOKS_SQL = {
    "books_schema.sql": "e91ddc1bc47ce2736cc4f9ad4b7aadf6981d60d3",
    "books_sample.sql": "7ce3eec4c4c4a570eab6d82566de2eb45119fd81",
}


def scripts():
    yield (ROOT / "database/schema.sql").read_text(encoding="utf-8")
    for filename, blob in BOOKS_SQL.items():
        try:
            data = subprocess.check_output(["git", "cat-file", "blob", blob], cwd=ROOT)
        except (OSError, subprocess.CalledProcessError) as error:
            raise SystemExit(
                f"Missing {filename}. Run git fetch origin feature/books-mehmet "
                "in a full clone, then retry."
            ) from error
        yield data.decode("utf-8")
    for name in ("reviews_schema.sql", "reviews_book_fk.sql", "reviews_report.sql"):
        yield (ROOT / "database" / name).read_text(encoding="utf-8")


def setup_statements():
    # Only handle the simple setup scripts above. Stop before creating a DB
    # if a future schema adds a different database or destructive statements.
    for source in scripts():
        sql = re.sub(r"(?m)^\s*--[^\n]*", "", source)
        for part in sql.split(";"):
            stmt = part.strip()
            if not stmt or stmt.upper() == "USE OPENLIBRARY_DB":
                continue
            if not stmt.upper().startswith((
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
        cur.execute("CREATE DATABASE openlibrary_reviews_demo CHARACTER SET utf8mb4")
        cur.execute("USE openlibrary_reviews_demo")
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
