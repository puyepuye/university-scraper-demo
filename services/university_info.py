from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    )
}
LINK_KEYWORDS = ["about", "admission", "academ", "research", "sustain", "contact"]


def _clean_text(value):
    if not value:
        return ""
    return " ".join(value.split())


def _extract_relevant_links(soup, base_url):
    results = []
    seen_urls = set()

    for anchor in soup.find_all("a", href=True):
        href = (anchor.get("href") or "").strip()
        link_text = _clean_text(anchor.get_text(" ", strip=True))
        if not href:
            continue

        absolute_url = urljoin(base_url, href)
        lower_text = link_text.lower()
        lower_url = absolute_url.lower()

        if not any(keyword in lower_text or keyword in lower_url for keyword in LINK_KEYWORDS):
            continue
        if absolute_url in seen_urls:
            continue

        seen_urls.add(absolute_url)
        results.append(
            {
                "text": link_text or absolute_url,
                "url": absolute_url,
            }
        )

        if len(results) >= 8:
            break

    return results


def _extract_visible_text_preview(soup):
    for element in soup(["script", "style", "noscript"]):
        element.extract()

    text = _clean_text(soup.get_text(" ", strip=True))
    if not text:
        return ""
    return text[:420] + ("..." if len(text) > 420 else "")


def scrape_university_page(url):
    try:
        response = requests.get(url, timeout=12, headers=REQUEST_HEADERS)
        response.raise_for_status()
    except requests.RequestException:
        return {
            "error": (
                "Could not fetch this page right now. "
                "Please check the URL and try again."
            )
        }

    soup = BeautifulSoup(response.text, "html.parser")

    title = _clean_text(soup.title.string if soup.title else "")
    meta_description_tag = soup.find("meta", attrs={"name": "description"})
    meta_description = _clean_text(meta_description_tag.get("content") if meta_description_tag else "")

    h1_tag = soup.find("h1")
    first_h1 = _clean_text(h1_tag.get_text(" ", strip=True) if h1_tag else "")

    h2_headings = []
    for heading in soup.find_all("h2"):
        text = _clean_text(heading.get_text(" ", strip=True))
        if text:
            h2_headings.append(text)
        if len(h2_headings) >= 5:
            break

    relevant_links = _extract_relevant_links(soup, url)
    visible_text_preview = _extract_visible_text_preview(soup)

    return {
        "error": None,
        "title": title or "Not found",
        "meta_description": meta_description or "Not found",
        "first_h1": first_h1 or "Not found",
        "h2_headings": h2_headings,
        "relevant_links": relevant_links,
        "visible_text_preview": visible_text_preview or "Not found",
    }
