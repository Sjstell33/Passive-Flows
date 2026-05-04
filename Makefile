.PHONY: test h1h2-demo h1h2-real-public-fixture h1h2-real-public h1h2-evidence-package hash-file clean-outputs

test:
	PYTHONPATH=src python -m unittest discover -s tests -v

h1h2-demo:
	PYTHONPATH=src python -m passiveflows.h1_h2.pipeline --config config/project_config.json --mode demo --demo

h1h2-real-public-fixture:
	PYTHONPATH=src python -m passiveflows.h1_h2.pipeline --config config/project_config.json --mode fixture --input data/raw_public/fixtures/ici_active_index_monthly_fixture.csv

h1h2-real-public:
	@if [ ! -f data/raw_public/manual/ici_active_index_monthly.csv ]; then \
		echo "Missing manual input: data/raw_public/manual/ici_active_index_monthly.csv"; \
		echo "No fixture fallback is allowed. Manual path is analyst-only."; \
		exit 2; \
	fi
	PYTHONPATH=src python -m passiveflows.h1_h2.pipeline --config config/project_config.json --input data/raw_public/manual/ici_active_index_monthly.csv --mode real_public

h1h2-evidence-package:
	PYTHONPATH=src python -m passiveflows.handoff.package --config config/project_config.json --scope h1_h2

hash-file:
	@if [ -z "$(FILE)" ]; then echo "Usage: make hash-file FILE=<path>"; exit 2; fi
	PYTHONPATH=src python -c "from passiveflows.hashing import sha256_file; print(sha256_file('$(FILE)'))"

clean-outputs:
	rm -f outputs/tables/*.csv outputs/manifests/*.csv outputs/run_logs/*.json outputs/whitepaper_handoff/*
