Step 1: Populate `data/raw_public/manual/ici_active_index_monthly.csv` using the S001 extraction guide.

Step 2: Run:
`make hash-file FILE=data/raw_public/manual/ici_active_index_monthly.csv`

Step 3: Add SHA to `control/source_validation_log.csv` with `source_id=S001`, `validation_status=extracted_unverified`, `approved_for_descriptive_claims=false`.

Step 4: Run:
`make h1h2-real-public`

Step 5: Review:
- `outputs/whitepaper_handoff/H1_H2_data_quality_report.md`
- `outputs/manifests/h1_h2_real_public_audit_summary.json`

Step 6: After human review set:
- `validation_status=evidence_approved`
- `approved_for_descriptive_claims=true`
- `approved_claim_ids=C001;C002;C003;C007;C008;C010;C047;C048`
- `approved_exhibit_ids=E01;E02;E03;E04;E18`

Step 7: Rerun:
`make h1h2-real-public`
`make h1h2-evidence-package`

Step 8: Send only whitepaper handoff artifacts to the research-grade intelligence aide.
