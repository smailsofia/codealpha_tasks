# Task 1 – Data Redundancy Removal System

## Objective
Prevent duplicate and invalid data from entering a cloud database by validating every new entry against the existing data.

## How it works
1. **Validation:** invalid or incomplete entries are classified as `false_positive`.
2. **Redundancy check:** a SHA-256 fingerprint of the email, and the phone number, are compared with the existing records. A match is classified as `redundant`.
3. **Unique append:** only unique and verified entries are inserted.
4. **Traceability:** rejected entries are stored in a `rejected` table with their label and reason.
5. `UNIQUE` constraints in the database block duplicates even when two requests arrive at the same time.

## Tools used
| Tool | Why |
|------|-----|
| Python | Application logic |
| Flask | REST API (`/api/data`, `/api/stats`) |
| SHA-256 (`hashlib`) | Fast and reliable duplicate detection |
| SQLite | Local testing, no installation needed |
| PostgreSQL (Azure) | Cloud database |
| Azure App Service | Public hosting of the API |

## API
| Method | Route | Description |
|--------|-------|-------------|
| POST | `/api/data` | Add an entry (`name`, `email`, `phone`) |
| GET | `/api/data` | List stored records |
| GET | `/api/stats` | Count of added and rejected entries |

## Run locally
```bash
pip install -r requirements.txt
python test_app.py
```
Expected output: `added`, then `redundant`, then `false_positive`, then statistics.

## Screenshots
![Test output](screenshots/test_output.png)
