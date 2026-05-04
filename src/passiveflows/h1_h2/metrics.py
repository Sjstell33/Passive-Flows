from collections import defaultdict
from datetime import datetime
from statistics import mean, stdev

GROUP_COLS = ["universe", "asset_class", "wrapper", "denominator_label"]


def _key(r): return tuple(r[c] for c in GROUP_COLS)
def _dt(r): return datetime.fromisoformat(str(r["date"]))

def _group_sorted(records):
    g = defaultdict(list)
    for r in records: g[_key(r)].append(dict(r))
    for k in g: g[k].sort(key=_dt)
    return g

def calculate_passive_share(records):
    out=[]
    for r in records:
        r=dict(r); denom=r["passive_aum"]+r["active_aum"]; r["passive_share"]=None if denom==0 else r["passive_aum"]/denom; out.append(r)
    return out

def calculate_indexed_to_active_ratio(records):
    out=[]
    for r in records:
        r=dict(r); r["indexed_to_active_ratio"]=None if r["active_aum"]==0 else r["passive_aum"]/r["active_aum"]; out.append(r)
    return out

def calculate_organic_growth(records):
    out=[]
    for _,rows in _group_sorted(records).items():
        pa=pp=None
        for r in rows:
            r=dict(r); r["prior_active_aum"]=pa; r["prior_passive_aum"]=pp
            r["active_organic_growth"]=None if pa in (None,0) else r["active_net_flow"]/pa
            r["passive_organic_growth"]=None if pp in (None,0) else r["passive_net_flow"]/pp
            out.append(r); pa=r["active_aum"]; pp=r["passive_aum"]
    return out

def calculate_flow_gap(records):
    out=[]
    for r in records:
        r=dict(r); a=r.get("active_organic_growth"); p=r.get("passive_organic_growth")
        r["flow_gap"]=None if a is None or p is None else p-a; out.append(r)
    return out

def decompose_aum_change(records):
    out=[]
    for _,rows in _group_sorted(records).items():
        pa=pp=None
        for r in rows:
            r=dict(r)
            r["active_aum_change"]=None if pa is None else r["active_aum"]-pa
            r["passive_aum_change"]=None if pp is None else r["passive_aum"]-pp
            r["estimated_active_market_appreciation_component"]=None if pa is None else pa*r["active_return"]
            r["estimated_passive_market_appreciation_component"]=None if pp is None else pp*r["passive_return"]
            r["active_flow_component"]=r["active_net_flow"]; r["passive_flow_component"]=r["passive_net_flow"]
            r["active_residual_aum_change"]=None if r["active_aum_change"] is None else r["active_aum_change"]-r["active_flow_component"]-r["estimated_active_market_appreciation_component"]
            r["passive_residual_aum_change"]=None if r["passive_aum_change"] is None else r["passive_aum_change"]-r["passive_flow_component"]-r["estimated_passive_market_appreciation_component"]
            out.append(r); pa=r["active_aum"]; pp=r["passive_aum"]
    return out

def calculate_rolling_flow_gap(records, window):
    out=[]
    for _,rows in _group_sorted(records).items():
        vals=[]
        for r in rows:
            r=dict(r); vals.append(r.get("flow_gap")); good=[x for x in vals[-window:] if x is not None]
            r["rolling_flow_gap"]=mean(good) if len(vals)>=window and len(good)==window else None; out.append(r)
    return out

def calculate_passive_crowding_zscore(records, window):
    out=[]
    for _,rows in _group_sorted(records).items():
        vals=[]
        for r in rows:
            r=dict(r); vals.append(r.get("passive_share")); w=vals[-window:]
            if len(vals)<window or any(v is None for v in w): r["passive_crowding_zscore"]=None
            else:
                m=mean(w); s=stdev(w) if len(w)>1 else 0
                r["passive_crowding_zscore"]=None if s==0 else (r["passive_share"]-m)/s
            out.append(r)
    return out
