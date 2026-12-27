from app import query

rows = query(
    "SELECT reason, payload FROM rejected WHERE label = 'false_positive'",
    fetch="all",
)
for r in rows:
    print("Reason :", r["reason"])
    print("Payload:", r["payload"])