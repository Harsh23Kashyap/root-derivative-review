"""One frozen CPU-only equation-level study; no model inference."""
from pathlib import Path
import json,hashlib,time,signal,subprocess,math,cmath,sys
import numpy as np
import torch
import mpmath as mp
R=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pair(z):
 z=complex(z)
 return [float(z.real),float(z.imag)] if math.isfinite(z.real) and math.isfinite(z.imag) else None
def finite(z):return z is not None and all(math.isfinite(x) for x in z)
def oracle(row):
 with mp.workdps(80):
  a,b,c=[mp.mpf(float.fromhex(x)) for x in row['coefficient_hex']];d=b*b-4*a*c;s=mp.sqrt(d);root=(-b+s)/(2*a);j=-1/s if d else None
  return {'regime':'real' if d>0 else 'complex' if d<0 else 'repeated','root':[mp.nstr(mp.re(root),82),mp.nstr(mp.im(root),82)],'derivative':None if j is None else [mp.nstr(mp.re(j),82),mp.nstr(mp.im(j),82)]}
def wrong(answer,truth):
 if truth['derivative'] is None:return answer is not None,None
 if not finite(answer):return True,None
 with mp.workdps(80):
  ref=mp.mpc(*[mp.mpf(x) for x in truth['derivative']]);observed=mp.mpc(*[mp.mpf(float(x)) for x in answer]);error=abs(observed-ref)/abs(ref)
  return bool(error>mp.mpf('.01')),float(error)
def priorities(row,root):
 if not finite(root):return None,None
 a,b,c=row['coefficients'];t=complex(*root);scale=abs(a)*abs(t)**2+abs(b)*abs(t)+abs(c);res=abs(a*t*t+b*t+c);den=abs(2*a*t+b)**2
 u=np.finfo(np.float32 if row['dtype']=='float32' else np.float64).eps/2;gamma=16*u/(1-16*u)
 residual=res/scale if scale else math.inf;condition=2*abs(a)*(res+gamma*scale)/den if den else math.inf
 return (float(residual) if math.isfinite(residual) else None,float(condition) if math.isfinite(condition) else None)
def stable64(row):
 a,b,c=row['coefficients'];d=b*b-4*a*c
 if d==0:return pair(-b/(2*a)),None
 if d>0:
  q=-.5*(b+math.copysign(math.sqrt(d),b));t=max(q/a,c/q) if q else -b/(2*a)
 else:t=(-b+cmath.sqrt(d))/(2*a)
 slope=2*a*t+b
 return pair(t),pair(-1/slope) if slope else None

def newton_batch(rows):
 dtype=torch.float32 if rows[0]['dtype']=='float32' else torch.float64
 a=torch.tensor([x['coefficients'][0] for x in rows],dtype=dtype,device='cpu');b=torch.tensor([x['coefficients'][1] for x in rows],dtype=dtype,device='cpu');c=torch.tensor([x['coefficients'][2] for x in rows],dtype=dtype,device='cpu',requires_grad=True)
 center=-b/(2*a);t=torch.complex(center+1,torch.full_like(center,.1));traces=[]
 for iteration in range(21):
  traces.append(t.detach().numpy().copy())
  if iteration<20:t=t-(a*t*t+b*t+c)/(2*a*t+b)
 implicit=(-1/(2*a*t+b)).detach().numpy();gr=torch.autograd.grad(t.real.sum(),c,retain_graph=True)[0];gi=torch.autograd.grad(t.imag.sum(),c)[0];backprop=torch.complex(gr,gi).detach().numpy();result=[]
 for i,row in enumerate(rows):
  root=pair(traces[-1][i]);residual,condition=priorities(row,root);stable_root,stable_j=stable64(row)
  result.append(dict(row,newton_root=root,implicit_derivative=pair(implicit[i]),backprop_derivative=pair(backprop[i]),iteration_trace=[pair(t[i]) for t in traces],residual_priority=residual,condition_priority=condition,stable64_root=stable_root,stable64_derivative=stable_j))
 return result

def source_equation():
 c=torch.tensor([-10.**(-i/4) for i in range(121)],dtype=torch.float64,requires_grad=True,device='cpu');out=[]
 for steps in [7,20,50]:
  t=torch.ones_like(c)
  for _ in range(steps):t=t-(t*t+c)/(2*t)
  back=torch.autograd.grad(t.sum(),c)[0];implicit=-1/(2*t)
  for i in range(len(c)):
   value=float(c[i]);row={'coefficient_hex':[float(1).hex(),float(0).hex(),value.hex()]};truth=oracle(row)
   out.append({'id':f'figure1-n{steps}-k{i:03d}','newton_iterations':steps,'c':value,'c_hex':value.hex(),'root':pair(float(t[i].detach())),'backprop_derivative':pair(float(back[i])),'implicit_derivative':pair(float(implicit[i].detach())),'oracle':truth})
 return out

def main():
 freeze=json.loads((R/'STUDY_FREEZE.json').read_text())
 for name,h in freeze['files'].items():
  assert digest(R/name)==h,name
  blob=subprocess.check_output(['git','show','HEAD:'+name],cwd=R);assert hashlib.sha256(blob).hexdigest()==h,'Git blob '+name
 out=R/'first-results';assert not out.exists(),'Do not overwrite earlier attempt';out.mkdir();receipt={'state':'running','started':time.time(),'freeze_sha256':digest(R/'STUDY_FREEZE.json'),'gpu_used':False,'model_inference':False}
 def save(): (out/'execution.json').write_text(json.dumps(receipt,indent=2)+'\n')
 def stop(*_):raise TimeoutError('Frozen900second collection limit')
 signal.signal(signal.SIGALRM,stop);signal.alarm(900);save();torch.set_num_threads(1)
 try:
  rows=json.loads((R/'CASES.json').read_text());records=[];base_start=time.perf_counter()
  for dtype in ['float32','float64']:records.extend(newton_batch([r for r in rows if r['dtype']==dtype]))
  base_seconds=time.perf_counter()-base_start;lookup={x['id']:x for x in records};policies={}
  for name,key in [('residual','residual_priority'),('condition','condition_priority'),('random',None)]:
   selected=[]
   for dtype in ['float32','float64']:
    group=sorted([x for x in records if x['dtype']==dtype],key=lambda x:x['id']);assert len(group)==960
    if key:group=sorted(group,key=lambda x:(-(x[key] if x[key] is not None else math.inf),x['id']));selected.extend(x['id'] for x in group[:240])
    else:selected.extend(group[i]['id'] for i in np.random.default_rng(2026121608).choice(len(group),240,replace=False))
   assert len(set(selected))==480
   begin=time.perf_counter();recomputed={i:oracle(lookup[i]) for i in selected};elapsed=time.perf_counter()-begin
   policies[name]={'selected_ids':selected,'recomputed':recomputed,'fresh_high_precision_solves':len(recomputed),'high_precision_seconds':elapsed}
  # Truth is constructed only after the reference-blind policies selected and executed.
  truth={r['id']:oracle(r) for r in records}
  for r in records:
   r['oracle']=truth[r['id']];r['outcomes']={}
   for name,answer in [('base_implicit',r['implicit_derivative']),('base_backprop',r['backprop_derivative']),('stable64',r['stable64_derivative'])]:
    failed,error=wrong(answer,r['oracle']);r['outcomes'][name]={'derivative':answer,'failed':failed,'relative_error':error}
   for name,policy in policies.items():
    if r['id'] in policy['recomputed']:
     q=policy['recomputed'][r['id']]['derivative'];answer=[float(x) for x in q] if q is not None else None
    else:answer=r['implicit_derivative']
    failed,error=wrong(answer,r['oracle']);r['outcomes'][name]={'derivative':answer,'failed':failed,'relative_error':error,'escalated':r['id'] in policy['recomputed']}
  names=['base_implicit','base_backprop','stable64','residual','condition','random'];summary={'cases':len(records),'base_seconds':base_seconds,'case_grid_is_authored':True,'population_confidence_interval':None,'policies':{k:{n:v for n,v in value.items() if n!='recomputed'} for k,value in policies.items()},'failures':{n:sum(r['outcomes'][n]['failed'] for r in records) for n in names},'precision_strata':{d:{n:sum(r['outcomes'][n]['failed'] for r in records if r['dtype']==d) for n in names} for d in ['float32','float64']},'represented_regimes':{k:sum(r['oracle']['regime']==k for r in records) for k in ['real','complex','repeated']}}
  summary['primary_condition_minus_residual_failures']=summary['failures']['condition']-summary['failures']['residual'];summary['primary_rate_difference']=summary['primary_condition_minus_residual_failures']/1920
  figures=source_equation();(out/'cases.json').write_text(json.dumps(records,indent=2,allow_nan=False)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n');(out/'source-equation.json').write_text(json.dumps(figures,indent=2,allow_nan=False)+'\n');receipt.update(state='complete',cases=len(records),source_equation_rows=len(figures),torch=torch.__version__,numpy=np.__version__,mpmath=mp.__version__,elapsed_seconds=time.time()-receipt['started'])
 except BaseException as e:
  receipt.update(state='failed',error=f'{type(e).__name__}: {e}');raise
 finally:signal.alarm(0);receipt['ended']=time.time();save()
if __name__=='__main__':main()
