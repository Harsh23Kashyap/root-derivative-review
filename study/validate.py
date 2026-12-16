"""Independent Decimal/Fraction oracle and saved-result checker. No collector imports."""
from pathlib import Path
from fractions import Fraction
from decimal import Decimal,localcontext
import json,hashlib,math
import numpy as np
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dec_float(x):
 f=Fraction.from_float(float(x));return Decimal(f.numerator)/Decimal(f.denominator)
def expected(row):
 a,b,c=[Fraction.from_float(float.fromhex(x)) for x in row['coefficient_hex']];d=b*b-4*a*c
 with localcontext() as ctx:
  ctx.prec=100;aa=Decimal(a.numerator)/Decimal(a.denominator);bb=Decimal(b.numerator)/Decimal(b.denominator);dd=Decimal(d.numerator)/Decimal(d.denominator)
  if d>0:
   s=dd.sqrt();root=[(-bb+s)/(2*aa),Decimal(0)];j=[-1/s,Decimal(0)];regime='real'
  elif d<0:
   s=(-dd).sqrt();root=[-bb/(2*aa),s/(2*aa)];j=[Decimal(0),1/s];regime='complex'
  else:root=[-bb/(2*aa),Decimal(0)];j=None;regime='repeated'
  return regime,root,j

def assess(answer,j):
 if j is None:return answer is not None,None
 if answer is None:return True,None
 assert all(math.isfinite(x) for x in answer)
 with localcontext() as ctx:
  ctx.prec=100;v=[dec_float(x) for x in answer];error=(((v[0]-j[0])**2+(v[1]-j[1])**2)/(j[0]**2+j[1]**2)).sqrt();return error>Decimal('.01'),float(error)
def main():
 freeze=json.loads((R/'STUDY_FREEZE.json').read_text())
 for p,h in freeze['files'].items():assert sha(R/p)==h,p
 out=R/'first-results';receipt=json.loads((out/'execution.json').read_text());assert receipt['state']=='complete' and receipt['cases']==1920 and receipt['source_equation_rows']==363
 inputs=json.loads((R/'CASES.json').read_text());records=json.loads((out/'cases.json').read_text());summary=json.loads((out/'summary.json').read_text());lookup={r['id']:r for r in records};assert len(lookup)==1920 and set(lookup)=={r['id'] for r in inputs}
 names=['base_implicit','base_backprop','stable64','residual','condition','random'];counts={n:0 for n in names};strata={d:{n:0 for n in names} for d in ['float32','float64']};regimes={n:0 for n in ['real','complex','repeated']};priority={}
 for source in inputs:
  row=lookup[source['id']]
  for k,v in source.items():assert row[k]==v,(row['id'],k)
  regime,root,j=expected(source);regimes[regime]+=1;assert regime==row['oracle']['regime']
  with localcontext() as ctx:
   ctx.prec=100
   for actual,ref in zip(row['oracle']['root'],root):assert abs(Decimal(actual)-ref)<=Decimal('1e-65')*max(1,abs(ref))
   assert (row['oracle']['derivative'] is None)==(j is None)
   if j is not None:
    for actual,ref in zip(row['oracle']['derivative'],j):assert abs(Decimal(actual)-ref)<=Decimal('1e-65')*max(1,abs(ref))
  if row['newton_root'] is None:rp=cp=None
  else:
   a,b,c=source['coefficients'];z=complex(*row['newton_root']);scale=abs(a)*abs(z)**2+abs(b)*abs(z)+abs(c);res=abs(a*z*z+b*z+c);slope=abs(2*a*z+b)**2;epsilon=(np.float32 if source['dtype']=='float32' else np.float64)(2**(-24 if source['dtype']=='float32' else -53));gamma=16*epsilon/(1-16*epsilon);rp=res/scale if scale else math.inf;cp=2*abs(a)*(res+gamma*scale)/slope if slope else math.inf;rp=rp if math.isfinite(rp) else None;cp=cp if math.isfinite(cp) else None
  assert row['residual_priority']==rp and row['condition_priority']==cp
  priority[row['id']]=(rp,cp)
  assert len(row['iteration_trace'])==21 and row['iteration_trace'][-1]==row['newton_root']
  for name in names:
   result=row['outcomes'][name];failed,error=assess(result['derivative'],j);assert bool(failed)==result['failed'],(row['id'],name,'failure')
   if error is None:assert result['relative_error'] is None
   else:assert math.isclose(error,result['relative_error'],rel_tol=1e-10,abs_tol=1e-12),(row['id'],name,error,result['relative_error'])
   counts[name]+=bool(failed);strata[source['dtype']][name]+=bool(failed)
 for name,index in [('residual',0),('condition',1),('random',None)]:
  chosen=[]
  for dtype in ['float32','float64']:
   ids=sorted(r['id'] for r in inputs if r['dtype']==dtype)
   if index is None:chosen.extend(ids[i] for i in np.random.default_rng(2026121608).choice(len(ids),240,replace=False))
   else:chosen.extend(sorted(ids,key=lambda i:(-(priority[i][index] if priority[i][index] is not None else math.inf),i))[:240])
  assert chosen==summary['policies'][name]['selected_ids'];assert len(set(chosen))==480 and summary['policies'][name]['fresh_high_precision_solves']==480
  selected=set(chosen)
  for row in records:
   result=row['outcomes'][name];assert result['escalated']==(row['id'] in selected)
   if row['id'] not in selected:assert result['derivative']==row['implicit_derivative']
   elif row['oracle']['derivative'] is None:assert result['derivative'] is None
   else:assert result['derivative']==[float(x) for x in row['oracle']['derivative']]
 assert summary['failures']==counts and summary['precision_strata']==strata and summary['represented_regimes']==regimes
 assert summary['primary_condition_minus_residual_failures']==counts['condition']-counts['residual']
 assert summary['primary_rate_difference']==(counts['condition']-counts['residual'])/1920
 figure=json.loads((out/'source-equation.json').read_text());assert len(figure)==363
 max_back_error=0.
 for row in figure:
  c=row['c'];t=1.;d=0.
  for _ in range(row['newton_iterations']):
   f=t*t+c;slope=2*t;d=(2*f/(slope*slope))*d-1/slope;t=t-f/slope
  assert math.isclose(t,row['root'][0],rel_tol=1e-12,abs_tol=1e-30)
  actual=row['backprop_derivative'][0];delta=abs(actual-d)/max(1,abs(d));max_back_error=max(max_back_error,delta);assert delta<1e-8,(row['id'],actual,d)
  assert math.isclose(-1/(2*t),row['implicit_derivative'][0],rel_tol=1e-12)
  assert row['c_hex']==float(c).hex()
 proof={'passed':True,'protocol_precision_deviation':'Executed condition priority inherits NumPy scalar base precision; recorded binary64 policy intent requires separate deterministic arithmetic review. This validator validates the original as executed, not protocol compliance.','method':'Exact Fraction discriminant, independent100-digit Decimal square root, independent derivative-error/summary/budget recalculation; analytic Newton derivative recurrence for source-equation sweep. No collector imports.','cases':1920,'source_equation_rows':363,'source_equation_max_backprop_recurrence_relative_disagreement':max_back_error,'primary_difference':counts['condition']-counts['residual'],'failures':counts,'checks':{'all_frozen_hashes_unchanged':True,'represented_polynomial_oracle_agreement':True,'all_policy_selections_and_budgets':True,'all_failure_labels_and_summaries':True},'scope_limits':['Not a fresh PyTorch execution or author implementation replication','Priority proxies are not rigorous interval certificates','Authored finite coefficient grid; no population or physical collision claim']}
 (R/'qa/independent-validation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
if __name__=='__main__':main()
