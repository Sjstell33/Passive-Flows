import csv
from passiveflows.hashing import sha256_file

def _load_csv(path):
    with open(path, newline='', encoding='utf-8') as f: return list(csv.DictReader(f))

def load_claim_register(path): return _load_csv(path)
def load_source_register(path): return _load_csv(path)
def load_exhibit_catalog(path): return _load_csv(path)
def load_source_validation_log(path): return _load_csv(path)

def get_claim_ids(records): return {r['claim_id'] for r in records}
def get_source_ids(records): return {r['source_id'] for r in records}
def get_exhibit_ids(records): return {r['exhibit_id'] for r in records}

def get_validation_record_for_file(source_id, raw_file_path, source_validation_log):
    for r in source_validation_log:
        if r['source_id']==source_id and r['raw_file_path']==raw_file_path:
            return r
    return None

def validate_source_file_approved_for_claims(source_id, raw_file_path, claim_ids, source_validation_log):
    rec=get_validation_record_for_file(source_id, raw_file_path, source_validation_log)
    if not rec: return {'approved':False,'validation_status':'missing_validation_record'}
    expected=rec.get('raw_file_sha256','')
    actual=sha256_file(raw_file_path)
    if expected and expected!=actual: return {'approved':False,'validation_status':'hash_mismatch'}
    status=rec.get('validation_status','')
    approved_claims=[c.strip() for c in rec.get('approved_claim_ids','').split(';') if c.strip()]
    ok=status=='evidence_approved' and set(claim_ids).issubset(set(approved_claims))
    return {'approved':ok,'validation_status':status,'validation_id':rec.get('validation_id',''),'source_validation_status':rec.get('source_validation_status','pending'), 'raw_file_sha256':actual,'approved_for_descriptive_claims':rec.get('approved_for_descriptive_claims','false')}
