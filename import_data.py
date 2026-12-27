# Owner: Bora Bayram (820220318)
"""Import Editions and their Publishers for the Books already in MySQL.

Run importbook.py first. This script reads Books and fills Editions and
Publishers using Open Library's Works Editions endpoint.
"""

import re
import time

import requests

from publishers import read, write


EDITIONS_URL = "https://openlibrary.org/works/{work_id}/editions.json"


def first_value(values):
    if isinstance(values, list) and values:
        value = values[0]
        return str(value).strip()[:20] if value else None
    return None


def import_editions():
    books = read("SELECT book_id, title FROM Books ORDER BY title")
    session = requests.Session()
    imported = 0

    for book in books:
        work_id = book["book_id"]
        try:
            response = session.get(
                EDITIONS_URL.format(work_id=work_id),
                params={"limit": 10},
                timeout=30,
            )
            response.raise_for_status()
            entries = response.json().get("entries", [])
        except (requests.RequestException, ValueError) as exc:
            print(f"Could not retrieve editions for {work_id}: {exc}")
            time.sleep(1)
            continue

        for entry in entries:
            edition_key = entry.get("key", "")
            edition_id = edition_key.rsplit("/", 1)[-1]
            if not edition_id or not book.get("book_id"):
                continue

            publisher_id = None
            publisher_names = entry.get("publishers") or []
            if publisher_names:
                publisher_name = str(publisher_names[0]).strip()[:255]
                if publisher_name:
                    write(
                        "INSERT IGNORE INTO publishers (name) VALUES (%s)",
                        (publisher_name,),
                    )
                    rows = read(
                        "SELECT publisher_id FROM publishers WHERE name = %s",
                        (publisher_name,),
                    )
                    publisher_id = rows[0]["publisher_id"] if rows else None

            publish_date = str(entry.get("publish_date") or "")
            year_match = re.search(r"\b(1[0-9]{3}|20[0-9]{2}|21[0-9]{2})\b", publish_date)
            publish_year = int(year_match.group(1)) if year_match else None

            isbn = (
                first_value(entry.get("isbn_13"))
                or first_value(entry.get("isbn_10"))
            )
            languages = entry.get("languages") or []
            language = None
            if languages and isinstance(languages[0], dict):
                language_key = languages[0].get("key", "")
                language = language_key.rsplit("/", 1)[-1][:50] or None

            physical_format = entry.get("physical_format")
            if physical_format:
                physical_format = str(physical_format)[:100]

            title = str(entry.get("title") or book["title"])[:500]
            write(
                """INSERT IGNORE INTO editions
                   (edition_id, book_id, publisher_id, title, publish_year,
                    isbn, page_count, language, format)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (
                    edition_id[:32],
                    book["book_id"],
                    publisher_id,
                    title,
                    publish_year,
                    isbn,
                    entry.get("number_of_pages"),
                    language,
                    physical_format,
                ),
            )
            imported += 1

        print(f"Processed editions for: {book['title']}")
        time.sleep(1)

    session.close()
    print(f"Finished. Processed {imported} Edition records.")


if __name__ == "__main__":
    import_editions()
