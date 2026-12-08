"""FastAPI HTTP service exposing the fresher job feed."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"

app = FastAPI(
    title="Job Feed API",
    description="HTTP API for searching and filtering fresher-friendly job postings.",
    version="1.0.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    """Basic health check endpoint."""
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = Query(
        default=None,
        description="Filter jobs by city (case-insensitive, supports city aliases).",
    ),
    q: Optional[str] = Query(
        default=None,
        description="Case-insensitive substring search in job titles.",
    ),
    fresher_only: bool = Query(
        default=True,
        description="Return only fresher-eligible roles (0-1 years minimum experience).",
    ),
) -> list[dict[str, Any]]:
    """Return matching jobs as JSON sorted newest first."""
    jobs = load(str(DATA_PATH))
    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
