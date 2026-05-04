1) Populate S001 manual CSV in data/raw_public/manual only.
2) Run fixture mode for testing: make h1h2-real-public-fixture.
3) Run real-public mode: make h1h2-real-public.
4) Validate source via control/source_validation_log.csv.
5) Generate handoff: make h1h2-evidence-package.
Send only handoff outputs to research aide.
