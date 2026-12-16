"""Independently validate the corrected binary64 priority review."""
from pathlib import Path
import json,math,hashlib
from validate import expected,assess
R=Path(__file__).resolve().parents[1]
def main():
 original=json.loads((R/'first-results/cases.json').read_text());old_summary=json.loads((R/'first-results/summary.json').read_text());rows=json.loads((R/'arithmetic-review/cases.json').read_text());summary=json.loads((R/'arithmetic-review/summary.json').read_text());lookup={r['id']:r for r in rows};scores={};failures=0
 assert summary['source_case_sha256']==hashlib.sha256((R/'first-results/cases.json').read_bytes()).hexdigest()
 assert summary['source_summary_sha256']==hashlib.sha256((R/'first-results/summary.json').read_bytes()).hexdigest()
 for source in original:
  observed=lookup[source['id']]
  if source['newton_root'] is None:value=None
  else:
   a,b,c=[float(x) for x in source['coefficients']];z=complex(*source['newton_root']);u=float(2**(-24 if source['dtype']=='float32' else -53));gamma=16*u/(1-16*u);assert type(gamma) is float
   norm=abs(a)*abs(z)**2+abs(b)*abs(z)+abs(c);residual=abs(a*z*z+b*z+c);denominator=abs(2*a*z+b)**2
   value=2*abs(a)*(residual+gamma*norm)/denominator if denominator else math.inf;value=value if math.isfinite(value) else None
  assert observed['condition_priority_binary64']==value;scores[source['id']]=value
  _,_,j=expected(source);failed,error=assess(observed['derivative'],j);assert bool(failed)==observed['failed'];failures+=bool(failed)
  if error is None:assert observed['relative_error'] is None
  else:assert math.isclose(error,observed['relative_error'],rel_tol=1e-10,abs_tol=1e-12)
 chosen=[]
 for dtype in ['float32','float64']:
  ids=[r['id'] for r in original if r['dtype']==dtype];chosen.extend(sorted(ids,key=lambda i:(-(scores[i] if scores[i] is not None else math.inf),i))[:240])
 assert chosen==summary['selected_ids'];assert len(set(chosen))==480
 assert set(chosen)==set(old_summary['policies']['condition']['selected_ids'])
 assert summary['added_vs_first']==[] and summary['removed_vs_first']==[] and summary['selection_set_identical_to_first']
 for r in original:
  q=lookup[r['id']];assert q['escalated']==(r['id'] in set(chosen))
  assert q['derivative']==r['outcomes']['condition']['derivative'] and q['failed']==r['outcomes']['condition']['failed']
 assert failures==summary['corrected_condition_failures']==590
 assert summary['corrected_primary_difference']==failures-old_summary['failures']['residual']==-140
 proof={'passed':True,'scope':'Independent native-Python binary64 priority arithmetic, exact-budget selection and100-digit Decimal/Fraction failure labels; all1920cases. Original measurement not rerun.','corrected_policy_selection_set_identical_to_first':True,'all_derivatives_and_failure_labels_identical_to_first':True,'primary_difference':-140,'condition_failures':590,'residual_failures':730,'stable64_failures':0,'protocol_precision_deviation_preserved':True,'fresh_replication':False}
 (R/'qa/arithmetic-review-independent-validation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
if __name__=='__main__':main()
