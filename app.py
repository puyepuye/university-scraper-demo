import os
from flask import Flask, render_template, request, session

from services.exporters import rankings_csv_response
from services.rankings import get_rankings_for_university
from services.university_info import scrape_university_page
from services.validators import validate_url, fuzzy_match_university


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/scrape-university")
def scrape_university():
    website_url = request.form.get("website_url", "").strip()

    if not validate_url(website_url):
        return render_template(
            "university_result.html",
            error="Please enter a valid URL (include http:// or https://).",
            website_url=website_url,
            result=None,
        )

    result = scrape_university_page(website_url)
    if result.get("error"):
        return render_template(
            "university_result.html",
            error=result["error"],
            website_url=website_url,
            result=None,
        )

    return render_template(
        "university_result.html",
        error=None,
        website_url=website_url,
        result=result,
    )


@app.post("/rankings")
def rankings():
    university_name = request.form.get("university_name", "").strip()

    if not university_name:
        return render_template(
            "rankings_result.html",
            error="Please enter a university name.",
            input_name=university_name,
            matched_name=None,
            score=None,
            rows=[],
        )

    matched_name, score = fuzzy_match_university(university_name)
    if not matched_name:
        return render_template(
            "rankings_result.html",
            error=(
                "University not recognized. Please try a more complete name "
                "(for example: 'University of Oxford')."
            ),
            input_name=university_name,
            matched_name=None,
            score=score,
            rows=[],
        )

    rows = get_rankings_for_university(matched_name)
    session["latest_rankings_rows"] = rows
    session["latest_rankings_university"] = matched_name

    return render_template(
        "rankings_result.html",
        error=None,
        input_name=university_name,
        matched_name=matched_name,
        score=score,
        rows=rows,
    )


@app.get("/download-rankings")
def download_rankings():
    rows = session.get("latest_rankings_rows")
    university_name = session.get("latest_rankings_university", "university")

    if not rows:
        return render_template(
            "rankings_result.html",
            error="No ranking results available yet. Please run a rankings search first.",
            input_name="",
            matched_name=None,
            score=None,
            rows=[],
        )

    return rankings_csv_response(rows, university_name)


if __name__ == "__main__":
    app.run(debug=True)
