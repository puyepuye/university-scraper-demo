import csv
import io

from flask import Response


def rankings_csv_response(rows, university_name):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["source", "ranking", "notes"])
    writer.writeheader()

    for row in rows:
        writer.writerow(
            {
                "source": row.get("source", ""),
                "ranking": row.get("ranking", ""),
                "notes": row.get("notes", ""),
            }
        )

    csv_content = output.getvalue()
    output.close()

    safe_name = "".join(ch for ch in university_name.lower().replace(" ", "_") if ch.isalnum() or ch == "_")
    filename = f"{safe_name or 'university'}_rankings.csv"

    return Response(
        csv_content,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
