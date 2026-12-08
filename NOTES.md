# Notes

- **What broke:** `normalize_city` missed alias keys on mixed/upper-case input, `min_years` took `nums[-1]` (picking the upper bound of ranges like `0-2 yrs`), and `dedupe` matched raw case-sensitive `(company, title, city)` tuples without stripping URL tracking parameters.
- **What changed:** Lowercased and whitespace-normalized city lookups before alias mapping; switched `min_years` to `min(int(n) for n in nums)`; updated `dedupe` to normalize `(company, title, city)` case-insensitively and strip tracking query parameters (`utm_*`, `ref`, `fbclid`, `gclid`, etc.) via `urllib.parse`.
- **Added:** Implemented `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py` (newest first by `posted_on`) and exposed `GET /jobs` (plus `/health`) in `app.py` with FastAPI, `pytest.ini`, and `requirements.txt`.
- **Discarded:** Discarded naive `url.split("?")[0]` stripping in favor of selective tracking-parameter filtering so meaningful query parameters (e.g., `?id=...`) remain distinct; skipped custom database/caching layers to keep the service stateless and lightweight.
