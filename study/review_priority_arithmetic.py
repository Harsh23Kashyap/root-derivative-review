"""Post-measurement deterministic review of the protocol's binary64 priority formula.

Preserves first-results unchanged; no new Newton/grid measurements. This is an
implementation correction audit, not a prospective fresh replication.
"""
from pathlib import Path
import json,math,hashlib,time
from collect import oracle,wrong
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=R/'arithmetic-review';assert not out.exists(),'Preserve first arithmetic review';out.mkdir()
 records=json.loads((R/'first-results/cases.json').read_text());original=json.loads((R/'first-results/summary.json').read_text());scores={}
 for row in records:
  if row['newton_root'] is None:scores[row['id']]=None;continue
  a,b,c=map(float,row['coefficients']);t=complex(*row['newton_root']);scale=float(abs(a)*abs(t)**2+abs(b)*abs(t)+abs(c));res=float(abs(a*t*t+b*t+c));slope=float(abs(2*a*t+b)**2);u=float(2.**(-24 if row['dtype']=='float32' else -53));gamma=float(16.*u/(1.-16.*u));value=float(2.*abs(a)*(res+gamma*scale)/slope) if slope else math.inf;scores[row['id']]=value if math.isfinite(value) else None
 chosen=[]
 for dtype in ['float32','float64']:
  ids=[r['id'] for r in records if r['dtype']==dtype];chosen.extend(sorted(ids,key=lambda i:(-(scores[i] if scores[i] is not None else math.inf),i))[:240])
 lookup={r['id']:r for r in records};start=time.perf_counter();recomputed={i:oracle(lookup[i]) for i in chosen};seconds=time.perf_counter()-start;results=[]
 for row in records:
  if row['id'] in recomputed:
   j=recomputed[row['id']]['derivative'];answer=None if j is None else [float(x) for x in j]
  else:answer=row['implicit_derivative']
  failed,error=wrong(answer,row['oracle']);results.append({'id':row['id'],'dtype':row['dtype'],'condition_priority_binary64':scores[row['id']],'escalated':row['id'] in recomputed,'derivative':answer,'failed':failed,'relative_error':error})
 first_ids=set(original['policies']['condition']['selected_ids']);now=set(chosen);count=sum(x['failed'] for x in results);summary={'analysis_type':'Deterministic implementation correction after first measurement; no new grid/Newton outputs, no tuned thresholds/budgets','original_protocol_deviation':'NumPy scalar promotion caused condition priority arithmetic in base precision instead of specified binary64','source_case_sha256':sha(R/'first-results/cases.json'),'source_summary_sha256':sha(R/'first-results/summary.json'),'cases':1920,'same480recompute_budget':len(chosen)==480,'selected_ids':chosen,'added_vs_first':sorted(now-first_ids),'removed_vs_first':sorted(first_ids-now),'selection_set_identical_to_first':now==first_ids,'corrected_condition_failures':count,'residual_failures':original['failures']['residual'],'stable64_failures':original['failures']['stable64'],'corrected_primary_difference':count-original['failures']['residual'],'corrected_rate_difference':(count-original['failures']['residual'])/1920,'fresh_high_precision_solves':len(recomputed),'high_precision_seconds':seconds,'population_confidence_interval':None}
 (out/'cases.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='selected_ids'},indent=2))
if __name__=='__main__':main()
