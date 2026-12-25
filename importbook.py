# Owner: Bora Bayram (820220318)
"""Import a small starter set of fantasy Works from the Open Library API.

Run after the Categories and Books tables have been created.
The script is idempotent because it uses INSERT IGNORE on Books.book_id.
"""

import time

import requests

from publishers import write


SEARCH_URL = "https://openlibrary.org/search.json"
WORK_URL = "https://openlibrary.org/works/{work_id}.json"
LIMIT = 30


def normalize_description(value):
    if isinstance(value, dict):
        value = value.get("value")
    if not isinstance(value, str):
        return None
    value = value.strip()
    return value[:2000] or None


def import_books():
    response = requests.get(
        SEARCH_URL,
        params={
            "q": "subject:fantasy",
            "limit": LIMIT,
            "fields": "key,title,first_publish_year,language,cover_i",
        },
        timeout=30,
    )
    response.raise_for_status()

    session = requests.Session()
    imported = 0
    for item in response.json().get("docs", []):
        work_key = item.get("key", "")
        work_id = work_key.rsplit("/", 1)[-1]
        title = item.get("title")

        if not work_id or not title:
            continue

        try:
            work_response = session.get(WORK_URL.format(work_id=work_id), timeout=30)
            work_response.raise_for_status()
            work = work_response.json()
        except (requests.RequestException, ValueError) as exc:
            print(f"Description skipped for {work_id}: {exc}")
            work = {}

        description = normalize_description(work.get("description"))
        languages = item.get("language") or []
        language = "eng" if "eng" in languages else (languages[0] if languages else None)
        cover_url = None
        if item.get("cover_i"):
            cover_url = f"https://covers.openlibrary.org/b/id/{item['cover_i']}-M.jpg"

        write(
            """INSERT IGNORE INTO Books
               (book_id, title, description, publish_year, language, cover_url)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (
                work_id[:32],
                title[:500],
                description,
                item.get("first_publish_year"),
                language[:50] if language else None,
                cover_url,
            ),
        )
        imported += 1
        print(f"Processed: {title}")
        time.sleep(1)

    session.close()
    print(f"Finished. Processed {imported} Books.")


if __name__ == "__main__":
    import_books()
