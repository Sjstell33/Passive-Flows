# Sprint 2A: H1-H2 real-public ingestion shell + QA hardening

Sprint 2A adds a manual real-public ingestion shell while keeping stdlib-only runtime.
Manual curated CSVs are used before scraping to preserve audit control and review discipline.

## Populate ICI template
1. Copy `data/raw_public/templates/ici_active_index_monthly_template.csv` to `data/raw_public/manual/ici_active_index_monthly.csv`.
2. Fill all required fields from approved extraction packets.
3. Keep `validation_status` as `pending_validation` unless formally verified.

## Run
- Demo mode: `make h1h2-demo`
- Real-public shell: `make h1h2-real-public`

Unverified public data cannot support final claims.
Deferred: H3, regressions, H4-H7, valuation, whitepaper generation, scraping.
