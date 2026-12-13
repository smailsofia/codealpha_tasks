# Task 1 – Data Redundancy Removal System

## Objective
Prevent duplicate and invalid data from entering a cloud database by validating every new entry against the existing data.

## Dataset
[Amazon Sales Dataset](LIEN-KAGGLE-ICI) (Kaggle) – product ratings and reviews. Each product is identified by its `product_id`. The same `product_id` appearing more than once is treated as redundant data.

## How it works
1. **Validation:** an entry that fails the rules below is classified as `false_positive`.
2. **Redundancy check:** a SHA-256 fingerprint of the `product_id` is compared with the existing records. A match is classified as `redundant`.
3. **Unique append:** only unique and verified entries are inserted.
4. **Traceability:** rejected entries are stored in a `rejected` table with their label and reason.
5. A `UNIQUE` constraint on the fingerprint blocks duplicates even when two requests arrive at the same time.

### Validation rules
- `product_id` and `product_name` are required
- prices must be valid numbers (`₹1,099` is converted to `1099`), the discounted price cannot exceed the actual price
- `rating` must be a number between 0 and 5
- `rating_count`, when present, must be a valid number

## Architecture
```
CSV file ──► test script ──► Flask API (Azure App Service) ──► PostgreSQL (Azure)
                              • validates                        • stores unique products
                              • computes SHA-256                 • UNIQUE constraint as a safety net
                              • classifies the entry
```

## Tools used
| Tool | Why |
|------|-----|
| Python | Application logic |
| Flask | REST API |
| SHA-256 (`hashlib`) | Fast and reliable duplicate detection |
| PostgreSQL | Relational database |
| Azure Database for PostgreSQL | Hosts the database in the cloud |
| Azure App Service | Public hosting of the API |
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
| Result | Count |
|--------|-------|
| Rows tested | ... |
| `added` | ... |
| `redundant` | ... |
| `false_positive` | ... |

The script compares the API results with an independent count of duplicates and prints `MATCH` when they agree.

## Cloud deployment
- Database: Azure Database for PostgreSQL – `<server-name>`
- Public API: `https://<app-name>.azurewebsites.net`

## Screenshots
![Test output](screenshots/test_output.png)
