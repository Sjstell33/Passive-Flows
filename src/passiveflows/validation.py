from collections import defaultdict
from datetime import datetime

def validate_required_columns(records, required):
    if not records: raise ValueError("No records provided")
    missing=[c for c in required if c not in records[0]]
    if missing: raise ValueError(f"Missing required columns: {missing}")

def validate_denominator_labels_present(records):
    for i,r in enumerate(records):
        if str(r.get("denominator_label"," ")).strip()=="": raise ValueError(f"Missing denominator_label at row {i}")

def validate_no_negative_aum_unless_allowed(records, allow_negative=False):
    if allow_negative: return
    for i,r in enumerate(records):
        if r["active_aum"]<0 or r["passive_aum"]<0: raise ValueError(f"Negative AUM at row {i}")

def validate_classification_values(records, allowed):
    bad=sorted({r["strategy_classification"] for r in records if r.get("strategy_classification") not in allowed})
    if bad: raise ValueError(f"Invalid strategy_classification values: {bad}")

def validate_no_duplicate_keys(records, key_cols):
    seen=set()
    for r in records:
        k=tuple(r[c] for c in key_cols)
        if k in seen: raise ValueError(f"Duplicate rows found for key columns: {key_cols}")
        seen.add(k)

def validate_date_order(records, group_cols):
    g=defaultdict(list)
    for r in records: g[tuple(r[c] for c in group_cols)].append(datetime.fromisoformat(str(r["date"])))
    for dates in g.values():
        if dates!=sorted(dates): raise ValueError("Dates must be sorted ascending within groups")

def validate_source_ids_present(records):
    for i,r in enumerate(records):
        if str(r.get("source_id"," ")).strip()=="": raise ValueError(f"Missing source_id at row {i}")

def validate_demo_data_flag(records):
    for i,r in enumerate(records):
        if "demo_data_flag" not in r or r["demo_data_flag"] is not True: raise ValueError(f"demo_data_flag must be true at row {i}")

def validate_exhibit_claim_ids_present(records):
    for i,r in enumerate(records):
        if str(r.get("claim_ids_supported"," ")).strip()=="": raise ValueError(f"claim_ids_supported missing at row {i}")

def _split_ids(v): return [x.strip() for x in str(v).split(';') if x.strip()]

def validate_manifest_claim_ids_exist(manifest_records, claim_register):
    valid={r['claim_id'] for r in claim_register}
    for row in manifest_records:
        for cid in _split_ids(row['claim_ids_supported']):
            if cid not in valid: raise ValueError(f"Unknown claim_id in manifest: {cid}")

def validate_manifest_source_ids_exist(manifest_records, source_register):
    valid={r['source_id'] for r in source_register}
    for row in manifest_records:
        for sid in _split_ids(row['source_ids']):
            if sid not in valid: raise ValueError(f"Unknown source_id in manifest: {sid}")

def validate_manifest_exhibit_ids_exist(manifest_records, exhibit_catalog):
    valid={r['exhibit_id'] for r in exhibit_catalog}
    for row in manifest_records:
        if row['exhibit_id'] not in valid: raise ValueError(f"Unknown exhibit_id in manifest: {row['exhibit_id']}")

def validate_demo_outputs_do_not_support_empirical_claims(manifest_records, claim_register):
    claim_map={r['claim_id']:r for r in claim_register}
    for row in manifest_records:
        if row.get('demo_data_flag') is True:
            if row.get('status') not in {'demo_only','methods_demo'}: raise ValueError('Demo manifest status must be demo_only or methods_demo')
            for cid in _split_ids(row['claim_ids_supported']):
                if claim_map[cid].get('demo_allowed','').lower()!='true': raise ValueError(f'Claim {cid} not demo_allowed')

def validate_allowed_language_consistency(manifest_records, claim_register, exhibit_catalog):
    lower_bad=['empirical support','proves','validated by market data']
    ex_map={r['exhibit_id']:r for r in exhibit_catalog}
    for row in manifest_records:
        if row.get('demo_data_flag') is True:
            al=str(row.get('allowed_language','')).lower(); pl=str(row.get('prohibited_language','')).lower()
            if any(k in al for k in lower_bad): raise ValueError('Allowed language implies empirical support for demo output')
            if 'do not claim' not in pl and 'empirical' not in pl: raise ValueError('Prohibited language must explicitly ban empirical interpretation')
            if row['exhibit_id'] in ex_map and ex_map[row['exhibit_id']]['allowed_language']!=row['allowed_language']:
                raise ValueError(f"Allowed language mismatch for exhibit {row['exhibit_id']}")
