import re

import requests
from bs4 import BeautifulSoup


REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    )
}


def _clean_text(value):
    if not value:
        return ""
    return " ".join(value.split())


def _extract_ranking_from_row(row):
    cells = row.find_all(["th", "td"])
    for cell in cells:
        text = _clean_text(cell.get_text(" ", strip=True))
        if re.match(r"^#?\d{1,4}$", text):
            return text.replace("#", "")
        if re.match(r"^\d{1,4}\s*[-=]\s*\d{1,4}$", text):
            return text
    return None


def _fetch_soup(url):
    response = requests.get(url, timeout=12, headers=REQUEST_HEADERS)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def _scrape_wikipedia_ranking_page(source_name, url, university_name):
    normalized_name = university_name.lower()

    try:
        soup = _fetch_soup(url)
        rows = soup.select("table.wikitable tr")
        for row in rows:
            row_text = _clean_text(row.get_text(" ", strip=True))
            if not row_text:
                continue
            if normalized_name not in row_text.lower():
                continue

            ranking = _extract_ranking_from_row(row) or "Found on page"
            return {
                "source": source_name,
                "ranking": ranking,
                "notes": "Matched university listing on source page.",
            }

        return {
            "source": source_name,
            "ranking": "Not found",
            "notes": "University name not found on this source.",
        }
    except requests.RequestException:
        return {
            "source": source_name,
            "ranking": "Not found",
            "notes": "Source unavailable or structure changed.",
        }


def get_rankings_for_university(university_name):
    # Keep each source independent so one failure never breaks the full result table.
    sources = [
        ("QS (Wikipedia ranking table)", "https://en.wikipedia.org/wiki/QS_World_University_Rankings"),
        (
            "Times Higher Education (Wikipedia table)",
            "https://en.wikipedia.org/wiki/Times_Higher_Education_World_University_Rankings",
        ),
        ("ARWU / Shanghai (Wikipedia table)", "https://en.wikipedia.org/wiki/Academic_Ranking_of_World_Universities"),
    ]

    rows = []
    for source_name, source_url in sources:
        try:
            rows.append(_scrape_wikipedia_ranking_page(source_name, source_url, university_name))
        except Exception:
            rows.append(
                {
                    "source": source_name,
                    "ranking": "Not found",
                    "notes": "Source unavailable or structure changed.",
                }
            )
    return rows
