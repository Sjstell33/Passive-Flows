# Passive-Flows

## Reproducible Research Operating Model

This repository is the starting point for a **thin, reproducible research codebase** supporting the whitepaper:

> Passive Saturation, Price Discovery, and Active-Manager Flow Reversion: A Research Framework for Identifying Asset-Manager Equity Torque

### Division of labor

- **Research aide:** source discovery, method design, claim discipline, drafting, red-team review.
- **Codebase:** empirical source of truth for tables, figures, regressions, scenarios, and tests.
- **Excel:** audit ledger and reviewer-facing model interface.
- **DOCX:** final synthesis and narrative.
- **Human review:** economic judgment, source validation, interpretation control.

Guiding principle: **the aide can propose, but the codebase computes.**

---

## Why this structure

The project should avoid:

1. **Irreproducibility** (unclear lineage from input data to outputs),
2. **Narrative creep** (strong prose before evidence is sufficiently tested),
3. **Audit difficulty** (reviewing finished prose is harder than reviewing generated artifacts).

This is especially important for quantitative/causal claims involving flow factorization, orthogonalization, return decomposition, and price-discovery design.

---

## Minimal repository target

```text
passive-flows-research/
├── README.md
├── pyproject.toml
├── requirements.txt or environment.yml
├── Makefile
├── config/
├── control/
├── data/
│   ├── raw_public/
│   ├── raw_vendor_exports/
│   ├── interim/
│   └── processed/
├── src/passiveflows/
├── notebooks/
├── tests/
├── outputs/
│   ├── tables/
│   ├── figures/
│   ├── regression_outputs/
│   ├── workbooks/
│   └── run_logs/
└── docs/
```

Suggested Python stack: `pandas`/`polars`, `numpy`, `statsmodels`, `linearmodels`, `scipy`, `scikit-learn`, `pyarrow`, `matplotlib`, `openpyxl`, `pytest`, config tooling (`pydantic`, `pyyaml`), and reproducibility helpers.

Optional robustness layer: R + `fixest` only if maintainable by the team.

---

## Build sequence (staged)

- **v0.1:** H1–H2 public-data pipeline and first exhibit package.
- **v0.2:** Source/claim register integration and claim-to-exhibit mapping.
- **v0.3:** Passive-flow factorization prototype (`F_t -> Q_t -> S_tilde`) on a limited universe.
- **v0.4+:** Extensions to H3/H4/H5/H6/H7 as data and validation capacity grow.

Do **not** overbuild all hypotheses simultaneously.

---

## First milestone outputs (H1–H2)

1. Passive share by denominator,
2. Active vs indexed AUM,
3. Active/passive organic-growth decomposition,
4. Rolling passive flow gap,
5. Active ETF classification guardrail,
6. Passive-crowding index prototype.

---

## Control rules to encode in code

- No chart without explicit denominator labels.
- No flow exhibit without market-appreciation adjustment.
- No fund-level aggregation without share-class rollup.
- No active ETF classification without wrapper + strategy labels.
- No regression output without sample, controls, FE/cluster conventions, and date conventions.
- No scenario output without source-backed assumptions (or explicit placeholder flags).

---

## Exhibit manifest requirement

Every exhibit should include:

- `exhibit_id`
- `chart_title`
- `hypothesis_supported`
- `claim_ids_supported`
- `input_files`
- `code_module`
- `config_file`
- `output_file`
- `date_generated`
- `data_version`
- `source_ids`
- `allowed_language`
- `prohibited_language`
- `status`
- `review_notes`

This ties outputs back to source and claim registers and enables auditability.

---

## Commands

- `make test`
- `make h1h2-demo`
- `make clean-outputs`


## Sprint 1A runtime note

The default demo/test path is stdlib-only and does not require pip installation.
Synthetic outputs are non-empirical and cannot support investment claims.
