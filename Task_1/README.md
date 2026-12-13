# Task 1 – Data Redundancy Removal System

## Objective
Prevent duplicate and invalid data from entering a cloud database by validating every new entry against the existing data.

## How it works
1. **Validation:** invalid or incomplete entries are classified as `false_positive`.
2. **Redundancy check:** a SHA-256 fingerprint of the email, and the phone number, are compared with the existing records. A match is classified as `redundant`.
3. **Unique append:** only unique and verified entries are inserted.
4. **Traceability:** rejected entries are stored in a `rejected` table with their label and reason.
5. `UNIQUE` constraints in the database block duplicates even when two requests arrive at the same time.

## Architecture
```
User ──► Flask API (Azure App Service) ──► PostgreSQL (Azure Database for PostgreSQL)
          • validates the data              • stores unique records
          • computes SHA-256                • UNIQUE constraints as a safety net
          • classifies the entry
```

## Tools used
| Tool | Why |
|------|-----|
| Python | Application logic |
| Flask | REST API (`/api/data`, `/api/stats`) |
| SHA-256 (`hashlib`) | Fast and reliable duplicate detection |
| PostgreSQL | Relational database that stores the data |
| Azure Database for PostgreSQL | Hosts the PostgreSQL database in the cloud |
| Azure App Service | Public hosting of the API |
| GitHub | Source code hosting |

## API
| Method | Route | Description |
|--------|-------|-------------|
| POST | `/api/data` | Add an entry (`name`, `email`, `phone`) |
| GET | `/api/data` | List stored records |
| GET | `/api/stats` | Count of added and rejected entries |

## Configuration
The database address is read from the `DATABASE_URL` environment variable:
```
postgresql://USER:PASSWORD@HOST:5432/DATABASE
```
Never commit the real password to GitHub.

## Run
```bash
pip install -r requirements.txt
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/DATABASE"
python test_app.py
```
On Windows PowerShell, use `$env:DATABASE_URL = "..."` instead of `export`.

## Test
`test_app.py` sends 650 entries: 500 valid, 100 duplicates and 50 invalid.

| Result | Expected count |
|--------|----------------|
| `added` | 500 |
| `redundant` | 100 |
| `false_positive` | 50 |

## Cloud deployment
- Database: Azure Database for PostgreSQL – `<server-name>`
- Public API: `https://<app-name>.azurewebsites.net`

## Screenshots
![Test output](screenshots/test_output.png)
![Azure portal](screenshots/azure_portal.png)
