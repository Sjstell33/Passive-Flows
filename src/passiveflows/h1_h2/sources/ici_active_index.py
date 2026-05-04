from datetime import date

REQ=['date','report_date','source_id','source_name','universe','asset_class','wrapper','strategy_classification','active_aum','passive_aum','active_net_flow','passive_net_flow','active_return','passive_return','denominator_label','classification_method','source_url','extraction_notes','validation_status','demo_data_flag']
VALID_ASSET={'domestic_equity','world_equity','hybrid','bond','total'}

def validate_ici_required_fields(records):
    if not records: raise ValueError('No ICI records provided')
    miss=[f for f in REQ if f not in records[0]]
    if miss: raise ValueError(f'Missing ICI required fields: {miss}')

def validate_ici_expected_categorical_values(records):
    for r in records:
        if r['source_id']!='S001': raise ValueError('source_id must equal S001')
        if r['wrapper']!='combined_mutual_fund_etf': raise ValueError('wrapper must be combined_mutual_fund_etf')
        if r['strategy_classification']!='ici_active_index_pair': raise ValueError('strategy_classification must be ici_active_index_pair')
        if r['asset_class'] not in VALID_ASSET: raise ValueError('invalid asset_class')

def validate_ici_date_conventions(records):
    for r in records:
        d=date.fromisoformat(r['date']); rd=date.fromisoformat(r['report_date'])
        if rd<d: raise ValueError('report_date must be >= date')

def validate_ici_numeric_units(records):
    for r in records:
        if float(r['active_aum'])<0 or float(r['passive_aum'])<0: raise ValueError('AUM must be nonnegative')

def validate_ici_denominator_label(records):
    for r in records:
        if r['denominator_label']!='active_plus_index_long_term_mf_etf_ex_fund_of_funds_ici': raise ValueError('invalid denominator_label')

def validate_ici_classification_method(records):
    for r in records:
        if r['classification_method']!='ICI_reported_active_index_columns_project_maps_index_to_passive': raise ValueError('invalid classification_method')

def validate_ici_total_vs_subcategories(records, aum_tol=100.0, flow_tol=25.0):
    bydate={}
    for r in records: bydate.setdefault(r['date'],[]).append(r)
    for _,rows in bydate.items():
        t=[x for x in rows if x['asset_class']=='total']
        if not t: continue
        t=t[0]; subs=[x for x in rows if x['asset_class']!='total']
        if abs(float(t['active_aum'])-sum(float(x['active_aum']) for x in subs))>aum_tol: raise ValueError('total active_aum mismatch')
        if abs(float(t['passive_aum'])-sum(float(x['passive_aum']) for x in subs))>aum_tol: raise ValueError('total passive_aum mismatch')

def validate_ici_missing_returns_not_inferred(records):
    for r in records:
        if str(r.get('active_return','')).strip() not in ('', 'None'): raise ValueError('active_return must be blank for S001')
        if str(r.get('passive_return','')).strip() not in ('', 'None'): raise ValueError('passive_return must be blank for S001')

def normalize_ici_active_index_records(records):
    validate_ici_required_fields(records); validate_ici_expected_categorical_values(records); validate_ici_date_conventions(records); validate_ici_numeric_units(records); validate_ici_denominator_label(records); validate_ici_classification_method(records); validate_ici_total_vs_subcategories(records); validate_ici_missing_returns_not_inferred(records)
    return records

def map_ici_to_aggregate_schema(records):
    out=[]
    for r in records:
        out.append({'date':r['date'],'source_id':r['source_id'],'universe':r['universe'],'asset_class':r['asset_class'],'wrapper':r['wrapper'],'strategy_classification':r['strategy_classification'],'active_aum':float(r['active_aum']),'passive_aum':float(r['passive_aum']),'active_net_flow':float(r['active_net_flow']),'passive_net_flow':float(r['passive_net_flow']),'active_return':None,'passive_return':None,'denominator_label':r['denominator_label'],'demo_data_flag':str(r['demo_data_flag']).lower()=='true'})
    return out
