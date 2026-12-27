import hashlib
import json
import math
import os
import re

import psycopg2
from flask import Flask, jsonify, request
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
DATABASE_URL = os.environ["DATABASE_URL"]


_conn = None


def query(sql, params=(), fetch=None):
    """Run one SQL statement on a single reused connection (reconnects if needed)."""
    global _conn
    for attempt in (1, 2):
        try:
            if _conn is None or _conn.closed:
                _conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
                _conn.autocommit = True
            with _conn.cursor() as cur:
                cur.execute(sql, params)
                if fetch == "one":
                    return cur.fetchone()
                if fetch == "all":
                    return cur.fetchall()
                return None
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            _conn = None
            if attempt == 2:
                raise


def init_db():
    query("""CREATE TABLE IF NOT EXISTS products (
        id SERIAL PRIMARY KEY,
        product_id TEXT NOT NULL,
        product_name TEXT NOT NULL,
        category TEXT,
        discounted_price NUMERIC(12,2) NOT NULL,
        actual_price NUMERIC(12,2) NOT NULL,
        rating NUMERIC(3,2) NOT NULL,
        rating_count INTEGER,
        fingerprint TEXT NOT NULL UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    query("""CREATE TABLE IF NOT EXISTS rejected (
        id SERIAL PRIMARY KEY,
        payload TEXT,
        label TEXT,
        reason TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")


def parse_number(value):
    """'₹1,099' -> 1099.0 ; '1,79,691' -> 179691.0 ; invalid -> None."""
    text = "" if value is None else str(value)
    cleaned = re.sub(r"[₹$,\s]", "", text)
    try:
        number = float(cleaned)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def validate(payload):
    """Return (clean_data, None) if the entry is valid, else (None, reason)."""
    product_id = str(payload.get("product_id") or "").strip().upper()
    name = " ".join(str(payload.get("product_name") or "").split())
    category = str(payload.get("category") or "").strip() or None
    discounted = parse_number(payload.get("discounted_price"))
    actual = parse_number(payload.get("actual_price"))
    rating = parse_number(payload.get("rating"))
    raw_count = str(payload.get("rating_count") or "").strip()

    if not product_id:
        return None, "missing product_id"
    if not name:
        return None, "missing product_name"
    if discounted is None or actual is None or discounted < 0 or actual <= 0:
        return None, "invalid price"
    if discounted > actual:
        return None, "discounted price higher than actual price"
    if rating is None or not 0 <= rating <= 5:
        return None, "invalid rating"
    count = None
    if raw_count:
        parsed = parse_number(raw_count)
        if parsed is None or parsed < 0:
            return None, "invalid rating_count"
        count = int(parsed)

    return {
        "product_id": product_id,
        "product_name": name,
        "category": category,
        "discounted_price": discounted,
        "actual_price": actual,
        "rating": rating,
        "rating_count": count,
    }, None


def reject(payload, label, reason, code):
    query(
        "INSERT INTO rejected (payload, label, reason) VALUES (%s, %s, %s)",
        (json.dumps(payload), label, reason),
    )
    return jsonify(status="rejected", label=label, reason=reason), code


@app.post("/api/data")
def add_data():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        payload = {}

    # 1. Validation: invalid entries are classified as false positives
    clean, error = validate(payload)
    if error:
        return reject(payload, "false_positive", error, 422)

    # 2. Redundancy check against existing data (SHA-256 of the product_id)
    fingerprint = hashlib.sha256(clean["product_id"].encode()).hexdigest()
    dup = query(
        "SELECT id FROM products WHERE fingerprint = %s",
        (fingerprint,),
        fetch="one",
    )
    if dup:
        return reject(payload, "redundant", f"duplicate of record {dup['id']}", 409)

    # 3. Append only unique and verified data (safe with concurrent requests)
    row = query(
        """INSERT INTO products
           (product_id, product_name, category, discounted_price,
            actual_price, rating, rating_count, fingerprint)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
           ON CONFLICT DO NOTHING RETURNING id""",
        (
            clean["product_id"], clean["product_name"], clean["category"],
            clean["discounted_price"], clean["actual_price"], clean["rating"],
            clean["rating_count"], fingerprint,
        ),
        fetch="one",
    )
    if row is None:
        return reject(payload, "redundant", "duplicate detected on insert", 409)
    return jsonify(status="added", id=row["id"]), 201


@app.get("/api/data")
def list_data():
    rows = query(
        """SELECT id, product_id, product_name, category,
                  discounted_price::float AS discounted_price,
                  actual_price::float AS actual_price,
                  rating::float AS rating, rating_count
           FROM products ORDER BY id LIMIT 100""",
        fetch="all",
    )
    return jsonify(rows)


@app.get("/api/stats")
def stats():
    added = query("SELECT COUNT(*) AS n FROM products", fetch="one")["n"]
    rejected = query(
        "SELECT label, COUNT(*) AS n FROM rejected GROUP BY label", fetch="all"
    )
    return jsonify(added=added, rejected={r["label"]: r["n"] for r in rejected})


init_db()

if __name__ == "__main__":
    app.run(debug=True)