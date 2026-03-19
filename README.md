# University Scraper Demo (Flask MVP)

Small Flask MVP proposal for RA position under Dr. Elizabeth Buckner; a university data collection demo.

## What It Does (2 Use cases)

1. Scrapes a university landing page and extracts:

- title
- meta description
- first H1
- up to 5 H2 headings
- up to 8 useful links
- short visible text preview

2.  Scrapes ranking-related results from 3 sources using a guarded flow:

- fuzzy match input university name against local known universities CSV
- if matched, query ranking sources and return structured rows (`source`, `ranking`, `notes`)
- supports CSV download of the latest ranking results

## Tech Stack

- Flask + Jinja templates
- requests + BeautifulSoup4
- rapidfuzz
- gunicorn (Render deployment)

## Run Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000`.

## Deploy to Render

- Service Type: Web Service
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`
