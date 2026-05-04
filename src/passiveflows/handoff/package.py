import argparse, csv, json
from pathlib import Path
from passiveflows.config import load_config
from passiveflows.io import read_csv_records, read_json, write_json

def write_csv(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def main(config, scope):
    cfg=load_config(config)
    manifest_path='outputs/manifests/h1_h2_real_public_exhibit_manifest.csv'
    if not Path(manifest_path).exists(): raise SystemExit('Run h1h2-real-public first to generate manifest.')
    man=read_csv_records(manifest_path)
    audit=read_json('outputs/manifests/h1_h2_real_public_audit_summary.json')
    ready='draft_ready_descriptive_only' if any(r.get('evidence_status')=='evidence_approved' and str(r.get('approved_for_descriptive_claims','')).lower()=='true' for r in man) else 'not_draft_ready'
    wh=Path('outputs/whitepaper_handoff'); wh.mkdir(parents=True,exist_ok=True)
    (wh/'H1_H2_evidence_packet.md').write_text(f"# H1/H2 Evidence Packet\n\nThis packet is {ready} status for empirical claims.\n\nScope\n- H1/H2 descriptive evidence only.\n- Why H1/H2 outputs cannot support H3 price-discovery claims.\n- Why H1/H2 outputs cannot support H6/H7 manager-economics claims.\n",encoding='utf-8')
    claims=[{'claim_id':c,'claim_wording':'stub','hypothesis_supported':'H1/H2','required_sources':'S001','sources_available':'S001','validation_status':audit['source_validation_status'],'evidence_status':man[0]['evidence_status'],'publication_readiness':'not_publishable','allowed_language':man[0]['allowed_language'],'prohibited_overclaim_language':man[0]['prohibited_language'],'evidence_packet_status':ready,'notes':'H3/H4/H5/H6/H7 not supported'} for c in ['C001','C002','C003','C006','C007','C008','C009','C010','C047','C048']]
    write_csv(str(wh/'H1_H2_claim_readiness.csv'),claims)
    cites=[{'source_id':'S001','source_name':'ICI Active and Index Investing','source_url':'https://www.ici.org','report_date':'from_input','raw_file_path':'data/raw_public/manual/ici_active_index_monthly.csv','raw_file_sha256':audit['raw_file_sha256'],'source_type':'public','exact_table_or_section':'from extraction_notes','variables_used':'AUM,flows','limitations':'No ownership/price-discovery/manager-economics inference','citation_note':'Long-term MF/ETF combined universe','validation_status':audit['source_validation_status']}]
    write_csv(str(wh/'H1_H2_source_citations.csv'),cites)
    write_csv(str(wh/'H1_H2_exhibit_manifest.csv'),man)
    (wh/'H1_H2_exhibit_captions.md').write_text('Allowed language:\n- '+man[0]['allowed_language']+'\nProhibited language:\n- '+man[0]['prohibited_language'],encoding='utf-8')
    (wh/'H1_H2_data_quality_report.md').write_text(f"Rows: {len(read_csv_records('outputs/tables/h1_h2_real_public_metrics.csv'))}\nValidation status: {audit['source_validation_status']}\nSource hash: {audit['raw_file_sha256']}\n",encoding='utf-8')
    ctx={'project_title':'Passive Saturation, Price Discovery, and Active-Manager Flow Reversion.','scope':'h1_h2','source_ids':['S001'],'claim_ids':[c['claim_id'] for c in claims],'exhibit_ids':[m['exhibit_id'] for m in man],'validated_metrics_summary':'descriptive-only pending/approved by validation status','allowed_claims':[man[0]['allowed_language']],'unsupported_claims':['H3/H4/H5/H6/H7 claims'],'prohibited_claims':[man[0]['prohibited_language']],'caveats':['No empirical inference from unverified/fixture data'],'source_validation_status':audit['source_validation_status'],'data_quality_summary':'See markdown report','generated_files':[str(p) for p in wh.iterdir()],'recommended_drafting_scope':'H1/H2 descriptive evidence only. Do not infer price discovery, alpha opportunity, flow reversion, manager economics, valuation, or investment recommendation.'}
    write_json(str(wh/'H1_H2_llm_context_pack.json'),ctx)

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--config',required=True); ap.add_argument('--scope',default='h1_h2'); a=ap.parse_args(); main(a.config,a.scope)
