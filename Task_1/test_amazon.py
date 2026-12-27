import csv
from collections import Counter

from app import app, query, validate

FILE = "amazon.csv"
LIMIT = None  # mets 300 pour un premier essai rapide, None pour tout le fichier
FIELDS = [
    "product_id", "product_name", "category",
    "discounted_price", "actual_price", "rating", "rating_count",
]

query("TRUNCATE products, rejected RESTART IDENTITY")
client = app.test_client()

results, expected = Counter(), Counter()
seen = set()

with open(FILE, newline="", encoding="utf-8-sig") as f:
    for i, row in enumerate(csv.DictReader(f)):
        if LIMIT and i >= LIMIT:
            break
        entry = {field: row.get(field) or "" for field in FIELDS}

        # Expected result: duplicates counted independently with a Python set
        clean, error = validate(entry)
        if error:
            expected["false_positive"] += 1
        elif clean["product_id"] in seen:
            expected["redundant"] += 1
        else:
            expected["added"] += 1
            seen.add(clean["product_id"])

        # Real result from the API and the PostgreSQL database
        body = client.post("/api/data", json=entry).get_json()
        results[body.get("label") or body["status"]] += 1
        if (i + 1) % 50 == 0:
            print(f"{i + 1} rows processed...", flush=True)

print("Rows tested:", sum(results.values()))
print("API results:     ", dict(results))
print("Expected results:", dict(expected))
print("MATCH" if results == expected else "MISMATCH - check the data")
print("Stats from API:", client.get("/api/stats").get_json())
print("Rejection reasons:")
for r in query(
    "SELECT label, reason, COUNT(*) AS n FROM rejected "
    "GROUP BY label, reason ORDER BY n DESC LIMIT 10",
    fetch="all",
):
    print(" ", r["label"], "|", r["reason"], "|", r["n"])