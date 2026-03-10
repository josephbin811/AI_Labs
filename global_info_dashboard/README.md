# AI Intelligence Ingestion MVP

FastAPI + PostgreSQL MVP for ingesting RSS/Atom feeds, storing feed entries, fetching article HTML, extracting article text, normalizing content, and exposing APIs for sources, feed entries, and documents.

## What This Project Does

- Manage RSS/Atom sources
- Ingest feed entries with `feedparser`
- Fetch article HTML with `httpx`
- Extract article text with `trafilatura`
- Normalize article text
- Deduplicate documents by normalized text hash
- Store feed entries and documents in PostgreSQL
- Run scheduled ingestion and document-fetch jobs with APScheduler
- Expose APIs for sources, feed entries, and documents

## Tech Stack

- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy 2.x
- APScheduler
- feedparser
- httpx
- trafilatura

## Project Structure

```text
app/
  api/routes/
  core/
  jobs/
  models/
  repositories/
  schemas/
  services/
  utils/
main.py
requirements.txt
.env.example
README.md
```

## Prerequisites

Before running this project, make sure the target machine has:

- Python 3.12 installed
- PostgreSQL installed and running
- A PostgreSQL database user with permission to create/use a database
- Internet access for RSS feed fetching and article fetching

## 1. Get the Code

If cloning from GitHub:

```bash
git clone <your-repo-url>
cd AI_Labs/global_info_dashboard
```

If you already have the folder locally, open a terminal in:

```text
C:\JosephWorkSpace\AI_Labs\global_info_dashboard
```

## 2. Create a Virtual Environment

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

After activation, confirm the Python version:

```bash
python --version
```

Expected:

```text
Python 3.12.x
```

## 3. Install Dependencies

Install Python packages:

```bash
pip install -r requirements.txt
```

This project uses `psycopg2-binary` by default for PostgreSQL access because it is generally easier to run locally, especially on Windows.

## 4. Create the PostgreSQL Database

Create a database for the project. Example:

```sql
CREATE DATABASE intel_ingestion;
```

If you want a dedicated local user:

```sql
CREATE USER intel_user WITH PASSWORD 'change_me';
GRANT ALL PRIVILEGES ON DATABASE intel_ingestion TO intel_user;
```

You can do this in `psql`, pgAdmin, DBeaver, or any PostgreSQL client.

## 5. Configure Environment Variables

Copy `.env.example` to `.env`.

### Windows PowerShell

```powershell
Copy-Item .env.example .env
```

### macOS / Linux

```bash
cp .env.example .env
```

Then edit `.env` with your local PostgreSQL settings.

Example:

```env
APP_NAME=AI Intelligence Ingestion MVP
API_PREFIX=/api
LOG_LEVEL=INFO

POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=intel_ingestion
POSTGRES_DRIVER=psycopg2

HTTP_TIMEOUT_SECONDS=20
USER_AGENT=intel-ingestion-mvp/0.1

FEED_INGESTION_JOB_MINUTES=1
DOCUMENT_FETCH_JOB_MINUTES=1
DOCUMENT_FETCH_BATCH_SIZE=10
```

You may also use a full SQLAlchemy URL instead:

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/intel_ingestion
```

If `DATABASE_URL` is set, it overrides the individual `POSTGRES_*` settings.

## 6. Start the API

Run:

```bash
uvicorn main:app --reload
```

Expected startup behavior:

- FastAPI starts on `http://127.0.0.1:8000`
- Database tables are created automatically on startup
- APScheduler starts background jobs automatically

## 7. Verify the Service

Open these URLs in a browser:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/redoc`

Expected health response:

```json
{
  "status": "ok",
  "app": "AI Intelligence Ingestion MVP"
}
```

## 8. Create Your First Source

Use the Swagger UI at `/docs`, or call the API directly.

Example request:

```bash
curl -X POST "http://127.0.0.1:8000/api/sources" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Example Feed\",\"url\":\"https://example.com/feed.xml\",\"feed_type\":\"rss\",\"is_active\":true,\"poll_interval_minutes\":30}"
```

Example payload:

```json
{
  "name": "Example Feed",
  "url": "https://example.com/feed.xml",
  "feed_type": "rss",
  "is_active": true,
  "poll_interval_minutes": 30
}
```

Then you can:

- Wait for the scheduler to ingest automatically
- Or manually trigger ingestion with `POST /api/sources/{source_id}/ingest`

## API Overview

### Sources

- `POST /api/sources`
- `GET /api/sources`
- `GET /api/sources/{source_id}`
- `PATCH /api/sources/{source_id}`
- `POST /api/sources/{source_id}/ingest`

### Feed Entries

- `GET /api/feed-entries`
- `GET /api/feed-entries/{entry_id}`

Query params:

- `source_id`
- `fetch_status`
- `limit`
- `offset`

### Documents

- `GET /api/documents`
- `GET /api/documents/{document_id}`

Query params:

- `source_id`
- `min_score`
- `limit`
- `offset`

## Scheduler Behavior

Two background jobs run automatically after startup:

- Feed ingestion job: checks active sources and ingests feeds when their polling interval is due
- Document fetch job: fetches pending feed entry pages, extracts article text, normalizes content, deduplicates by text hash, and stores documents

These intervals are controlled by:

- `FEED_INGESTION_JOB_MINUTES`
- `DOCUMENT_FETCH_JOB_MINUTES`
- `DOCUMENT_FETCH_BATCH_SIZE`

## Data Model Summary

- `sources`: feed sources and polling configuration
- `fetch_runs`: execution history for feed ingestion and document fetch jobs
- `feed_entries`: normalized feed metadata from RSS/Atom
- `documents`: fetched and extracted article content

## Common Problems

### PostgreSQL driver error

If you see errors related to `psycopg`, `libpq`, or `pq wrapper available`, make sure:

- `pip install -r requirements.txt` completed successfully
- Your environment is using `psycopg2-binary`
- Your `.env` does not force an old URL such as `postgresql+psycopg://...`

Use this instead:

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/intel_ingestion
```

### Connection refused / database not found

Check:

- PostgreSQL service is running
- Host and port are correct
- Username and password are correct
- The database already exists

### Permission denied on table creation

Your PostgreSQL user needs permission to create tables in the target database.

### Feed ingests but documents are not created

Possible causes:

- The feed entry link is invalid
- The article site blocks requests
- `trafilatura` cannot extract usable text from the page
- The article is a duplicate of an already stored document

Check:

- `GET /api/feed-entries`
- `GET /api/documents`
- application logs in the terminal

## Development Notes

- This MVP is synchronous by design to keep local setup simple
- There is no auth
- There is no frontend
- There is no vector database
- There is no LLM integration yet
- Tables are created automatically at app startup
- Deduplication is based on SHA-256 of normalized text

## Recommended Git Practice

Do not commit:

- `.env`
- `.venv/`
- `__pycache__/`
- local logs

Commit:

- source code
- `requirements.txt`
- `.env.example`
- `README.md`

## Quick Start Checklist

1. Install Python 3.12
2. Install PostgreSQL
3. Create database `intel_ingestion`
4. Create and activate virtual environment
5. Run `pip install -r requirements.txt`
6. Copy `.env.example` to `.env`
7. Update DB credentials in `.env`
8. Run `uvicorn main:app --reload`
9. Open `http://127.0.0.1:8000/docs`
10. Create a source and test ingestion
