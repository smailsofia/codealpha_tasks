# Task 1 – Data Redundancy Removal System

## Objective
Prevent duplicate and invalid data from entering a cloud database by validating every new entry against the existing data.

## Dataset
[Amazon Sales Dataset](LIEN-KAGGLE-ICI) (Kaggle): product ratings and reviews. Each product is identified by its `product_id`. A `product_id` that appears more than once is treated as redundant data.

The dataset file (`amazon.csv`) is not included in this repository. Download it from the link above and place it in this folder to run the test.

## How it works
1. **Validation:** an entry that fails the rules below is classified as `false_positive`.
2. **Redundancy check:** a SHA-256 fingerprint of the `product_id` is compared with the fingerprints of the existing records. A match is classified as `redundant`.
3. **Unique append:** only unique and verified entries are inserted into the database.
4. **Traceability:** rejected entries are stored in a `rejected` table with their label and reason.
5. A `UNIQUE` constraint on the fingerprint blocks duplicates in the database itself, even if two requests arrive at the same time.

### Validation rules
- `product_id` and `product_name` are required
- prices must be valid numbers (`₹1,099` is converted to `1099`), and the discounted price cannot exceed the actual price
- `rating` must be a number between 0 and 5
- `rating_count`, when present, must be a valid number

## Architecture
```
CSV file ──► test script ──► Flask API ──► PostgreSQL (Azure Database for PostgreSQL)
                             • validates     • stores unique products
                             • computes      • UNIQUE constraint as a safety net
                               SHA-256
                             • classifies
                               the entry
```

## Tools used
| Tool | Why |
|------|-----|
| Python | Application logic |
| Flask | REST API |
| SHA-256 (`hashlib`) | Fast and reliable duplicate detection |
| PostgreSQL | Relational database |
| Azure Database for PostgreSQL | Hosts the database in the cloud (Spain Central) |
| GitHub | Source code hosting |

## API
| Method | Route | Description |
|--------|-------|-------------|
| POST | `/api/data` | Add a product |
| GET | `/api/data` | List the first 100 stored products |
| GET | `/api/stats` | Count of added and rejected entries |

## Configuration
The database address is read from the `DATABASE_URL` environment variable:
```
postgresql://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require
```
Never commit the real password to GitHub.

## Run the test
Download `amazon.csv` from the dataset link and place it in this folder.
```bash
pip install -r requirements.txt
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require"
python test_amazon.py
```
On Windows PowerShell, use `$env:DATABASE_URL = "..."` instead of `export`.

## Results
Tested on the full dataset (1,465 rows) against Azure Database for PostgreSQL:

| Result | Count |
|--------|-------|
| Rows tested | 1465 |
| `added` | 1350 |
| `redundant` | 114 |
| `false_positive` | 1 |

The API results match an independent count made in Python (`MATCH`).

### Example of a false positive
One row has a corrupted rating (`"|"` instead of a number). The system classified it as `false_positive` (reason: `invalid rating`) and stored it in the `rejected` table:

```json
{"product_id": "B08L12N5H1", "rating": "|", "rating_count": "992"}
```

### Example of redundant data
114 rows repeat a `product_id` that was already stored. Each one is rejected as `redundant`, with the id of the original record (for example `duplicate of record 74`).

## Screenshots
![Test output](screenshots/test_output.png)

## Author
Sofia Smail
