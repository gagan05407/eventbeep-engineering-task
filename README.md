# job-feed-starter

A lightweight Python job feed and FastAPI backend that cleans `data/jobs.json` (325 fictional posts), filters fresher-eligible listings, deduplicates postings, normalizes city names, and exposes a searchable `GET /jobs` endpoint sorted newest first.

## Setup

Create a virtual environment (optional but recommended) and install dependencies:

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Run Tests

```bash
pytest -q
```

## Run the API

Start the FastAPI server with Uvicorn:

```bash
uvicorn app:app --reload
```

Interactive API docs will be available at `http://127.0.0.1:8000/docs`.

## API Usage

### `GET /jobs`

Query parameters:
- `city` (optional): Filter by city, case-insensitive, supports aliases (`Bangalore` -> `Bengaluru`, `Gurgaon` -> `Gurugram`, `Delhi` -> `New Delhi`, `Navi Mumbai` -> `Mumbai`).
- `q` (optional): Case-insensitive substring match against the job `title`.
- `fresher_only` (optional, default `true`): Include only roles accepting 0 or 1 years of experience.

Examples:

```bash
curl "http://127.0.0.1:8000/jobs"
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
curl "http://127.0.0.1:8000/jobs?city=bangalore&fresher_only=true"
```

### `GET /health`

Returns `{"status": "ok"}`.
