from datetime import datetime, timezone

def build_manifest(config_file,input_file,output_metrics,manifest_cfg,mode='demo',source_id='DEMO_SYNTH_H1_H2',validation_status='synthetic_only'):
    rows=[('E01','Passive share by denominator',['C001','C003']),('E02','Active versus indexed AUM',['C007']),('E03','Active/passive organic growth',['C008']),('E04','Rolling passive flow gap',['C009']),('E05','Passive-crowding index prototype',['C010'])]
    out=[]
    for e,t,c in rows:
        is_demo=(mode=='demo')
        allowed = manifest_cfg['allowed_language'] if is_demo else 'Public-source extraction loaded and transformed; descriptive claim not yet approved until source validation is complete.'
        prohibited = manifest_cfg['prohibited_language'] if is_demo else 'Do not claim empirical support until source validation is complete.'
        out.append({'exhibit_id':e,'exhibit_title':t,'hypothesis_supported':'H1/H2 only','claim_ids_supported':';'.join(c),'source_ids':source_id,'input_files':input_file,'output_files':output_metrics,'code_module':'passiveflows.h1_h2.pipeline','config_file':config_file,'date_generated':datetime.now(timezone.utc).isoformat(),'data_version':manifest_cfg.get('data_version','demo_v1'),'allowed_language':allowed,'prohibited_language':prohibited,'caveat':'Synthetic demo data only; no empirical interpretation.' if is_demo else 'Public-source extraction pending validation; descriptive use only.','status':'demo_only' if is_demo else 'methods_demo','demo_data_flag':is_demo,'evidence_status':'synthetic_demo' if is_demo else 'public_extraction_pending_validation','validation_status':validation_status,'source_validation_status':validation_status,'claim_publication_readiness':'not_publishable'})
    return out
