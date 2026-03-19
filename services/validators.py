import csv
from pathlib import Path
from urllib.parse import urlparse

from rapidfuzz import fuzz


DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "known_universities.csv"
CONFIDENCE_THRESHOLD = 80


def validate_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except Exception:
        return False


def normalize_university_name(name: str) -> str:
    return " ".join((name or "").strip().lower().split())


def _load_known_universities():
    universities = []
    if not DATA_PATH.exists():
        return universities

    with DATA_PATH.open("r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            name = (row.get("name") or "").strip()
            aliases_raw = (row.get("aliases") or "").strip()
            aliases = [part.strip() for part in aliases_raw.split("|") if part.strip()]

            if not name:
                continue

            searchable_names = [name, *aliases]
            universities.append(
                {
                    "canonical_name": name,
                    "searchable_names": searchable_names,
                }
            )
    return universities


def fuzzy_match_university(input_name: str, threshold: int = CONFIDENCE_THRESHOLD):
    normalized_input = normalize_university_name(input_name)
    if not normalized_input:
        return None, 0

    known_universities = _load_known_universities()
    best_score = 0
    best_match = None

    for university in known_universities:
        for candidate in university["searchable_names"]:
            candidate_normalized = normalize_university_name(candidate)
            score = fuzz.WRatio(normalized_input, candidate_normalized)
            if score > best_score:
                best_score = score
                best_match = university["canonical_name"]

    if best_score < threshold:
        return None, best_score
    return best_match, best_score
