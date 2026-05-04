import argparse
from datetime import datetime, timezone
from pathlib import Path
from passiveflows.config import load_config
from passiveflows.io import read_csv_records, write_csv_records, write_json, read_json
from passiveflows.logging_utils import make_run_id, git_commit_short
from passiveflows.validation import *
from passiveflows.h1_h2.metrics import *
from passiveflows.exhibits.manifest import build_manifest
from passiveflows.schemas import AggregatePassiveActiveTimeseries
from passiveflows.control import load_claim_register, load_source_register, load_exhibit_catalog, load_source_validation_log, validate_source_file_approved_for_claims
from passiveflows.h1_h2.sources.ici_active_index import normalize_ici_active_index_records, map_ici_to_aggregate_schema
from passiveflows.hashing import sha256_file

def _flags(r):
    r['has_required_aum_fields']=r.get('active_aum') is not None and r.get('passive_aum') is not None
    r['has_required_flow_fields']=r.get('active_net_flow') is not None and r.get('passive_net_flow') is not None
    r['has_required_return_fields']=r.get('active_return') is not None and r.get('passive_return') is not None
    r['can_compute_passive_share']=r['has_required_aum_fields']
    r['can_compute_organic_growth']=r['has_required_aum_fields'] and r['has_required_flow_fields']
    r['can_compute_market_appreciation_adjustment']=r['has_required_return_fields']
    r['can_compute_rolling_flow_gap']=True; r['can_compute_crowding_zscore']=True
    return r

def run(config_path:str,demo:bool=True,mode:str='demo',input_path:str|None=None):
    cfg=load_config(config_path); rules=load_config('config/classification_rules.json'); manifest_cfg=read_json('config/exhibit_manifest.json')
    if mode=='demo': input_file=str(Path(cfg['data_directories']['demo'])/'demo_aggregate_passive_active_timeseries.csv'); records=read_csv_records(input_file); evidence='demo_only'; synth='synthetic'
    elif mode=='fixture': input_file=input_path or 'data/raw_public/fixtures/ici_active_index_monthly_fixture.csv'; records=map_ici_to_aggregate_schema(normalize_ici_active_index_records(read_csv_records(input_file))); evidence='fixture_only'; synth='fixture'
    else:
        input_file=input_path or 'data/raw_public/manual/ici_active_index_monthly.csv'
        if not Path(input_file).exists(): print(f'Manual input file not found: {input_file}. Please populate from template.'); raise SystemExit(2)
        records=map_ici_to_aggregate_schema(normalize_ici_active_index_records(read_csv_records(input_file))); evidence='extracted_unverified'; synth='manual'
    raw_hash=sha256_file(input_file)
    validate_required_columns(records,list(AggregatePassiveActiveTimeseries().required_fields)); validate_denominator_labels_present(records); validate_no_negative_aum_unless_allowed(records); validate_classification_values(records,rules['allowed_strategy_classification']); validate_no_duplicate_keys(records,['date','universe','asset_class','wrapper','strategy_classification','denominator_label']); validate_date_order(records,['universe','asset_class','wrapper','denominator_label']); validate_source_ids_present(records)
    records=calculate_passive_share(records); records=calculate_indexed_to_active_ratio(records); records=calculate_organic_growth(records); records=calculate_flow_gap(records); records=decompose_aum_change(records); records=calculate_rolling_flow_gap(records,3); records=calculate_passive_crowding_zscore(records,3)
    val=load_source_validation_log(cfg['source_validation_log_path']); decision=validate_source_file_approved_for_claims(records[0]['source_id'],input_file,['C001'],val)
    if decision.get('validation_status')=='verified_public_source': evidence='descriptive_supported'
    if decision.get('validation_status')=='evidence_approved': evidence='evidence_approved'
    for r in records:
        _flags(r); r['insufficient_history_flag']=r.get('rolling_flow_gap') is None; r['validation_id']=decision.get('validation_id',''); r['raw_file_sha256']=raw_hash; r['evidence_status']=evidence; r['validation_status']=decision.get('validation_status',evidence); r['source_validation_status']=decision.get('source_validation_status',evidence); r['claim_publication_readiness']='not_publishable'; r['approved_for_descriptive_claims']=decision.get('approved_for_descriptive_claims','false'); r['synthetic_or_fixture_flag']=synth; r['allowed_language']='Public-source extraction loaded and transformed; descriptive claim not yet approved until source validation is complete.' if mode!='demo' else 'Demo output illustrates the calculation pipeline only.'; r['prohibited_language']='Passive owns a majority of the U.S. equity market. | Passive has impaired price discovery. | Active-flow reversion is underway.'
    prefix='h1_h2_demo' if mode=='demo' else ('h1_h2_real_public_fixture' if mode=='fixture' else 'h1_h2_real_public')
    metrics_out=str(Path(cfg['output_directories']['tables'])/f'{prefix}_metrics.csv'); write_csv_records(metrics_out,records)
    manifest=build_manifest(config_path,input_file,metrics_out,manifest_cfg,mode='demo' if mode=='demo' else 'real_public',source_id=records[0]['source_id'],validation_status=decision.get('validation_status',evidence))
    for m in manifest: m['raw_file_sha256']=raw_hash; m['validation_id']=decision.get('validation_id',''); m['evidence_status']=evidence; m['validation_status']=decision.get('validation_status',evidence); m['source_validation_status']=decision.get('source_validation_status',evidence); m['claim_publication_readiness']='not_publishable'; m['synthetic_or_fixture_flag']=synth; m['status']='demo_only' if mode=='demo' else 'methods_demo'
    claim_reg=load_claim_register(cfg['claim_register_path']); source_reg=load_source_register(cfg['source_register_path']); exhibit_cat=load_exhibit_catalog(cfg['exhibit_catalog_path'])
    validate_manifest_claim_ids_exist(manifest, claim_reg); validate_manifest_source_ids_exist(manifest, source_reg); validate_manifest_exhibit_ids_exist(manifest, exhibit_cat); validate_allowed_language_consistency(manifest, claim_reg, exhibit_cat)
    manifest_out=str(Path(cfg['output_directories']['manifests'])/f'{prefix}_exhibit_manifest.csv'); write_csv_records(manifest_out,manifest)
    ts=datetime.now(timezone.utc).isoformat().replace(':','-'); run_id=make_run_id(); run_log={'run_id':run_id,'timestamp':ts,'git_commit':git_commit_short(),'config_file':config_path,'input_files':[input_file],'output_files':[metrics_out,manifest_out],'raw_file_sha256':raw_hash,'validation_status':'passed','source_ids':[records[0]['source_id']],'claim_ids':['C001','C002','C003','C006','C007','C008','C009','C010'],'warnings':[],'demo_data_flag':mode=='demo','synthetic_data_disclaimer':'This packet is not draft-ready for empirical claims. It is a pipeline and validation artifact.'}
    run_log_out=str(Path(cfg['output_directories']['run_logs'])/f'run_log_{ts}.json'); write_json(run_log_out,run_log)
    audit={'run_id':run_id,'manifest_file':manifest_out,'claim_register_file':cfg['claim_register_path'],'source_register_file':cfg['source_register_path'],'exhibit_catalog_file':cfg['exhibit_catalog_path'],'raw_file_sha256':raw_hash,'claim_validation_status':'passed','source_validation_status':decision.get('validation_status',evidence),'exhibit_validation_status':'passed','demo_claim_guardrail_status':'passed','warnings':[],'synthetic_data_disclaimer':run_log['synthetic_data_disclaimer']}
    audit_out=str(Path(cfg['output_directories']['manifests'])/f'{prefix}_audit_summary.json'); write_json(audit_out,audit)
    print(f'Pipeline complete ({mode})')
    return {'metrics':metrics_out,'manifest':manifest_out,'run_log':run_log_out,'audit':audit_out}

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--config',required=True); p.add_argument('--demo',action='store_true'); p.add_argument('--mode',choices=['demo','fixture','real_public'],default='demo'); p.add_argument('--input',default=None); a=p.parse_args(); run(a.config,a.demo,a.mode,a.input)
