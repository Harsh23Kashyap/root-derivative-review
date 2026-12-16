from pathlib import Path
from fractions import Fraction
import json,numpy as np
R=Path(__file__).resolve().parents[1];rows=[]
for dtype in ['float32','float64']:
 for regime in ['real','complex']:
  for z in [-4,-1,0,1,4,16]:
   for j in range(0,31,2):
    for k in [-24,-12,0,12,24]:
     a=Fraction(2)**k;g=Fraction(2)**(-j);b=-2*a*z;c=a*(z*z+(-1 if regime=='real' else 1)*g*g);exact=[a,b,c];actual=[float(x) if dtype=='float64' else float(np.float32(float(x))) for x in exact]
     rows.append({'id':f'{dtype}-{regime}-z{z:+03d}-g{j:02d}-s{k:+03d}','dtype':dtype,'intended_regime':regime,'center':z,'half_gap_exponent':j,'scale_exponent':k,'intended_fractions':[str(x) for x in exact],'coefficients':actual,'coefficient_hex':[x.hex() for x in actual]})
assert len(rows)==1920 and len({x['id'] for x in rows})==1920
(R/'CASES.json').write_text(json.dumps(sorted(rows,key=lambda x:x['id']),indent=2)+'\n');print('Prepared1920 deterministic input cases; no roots/derivatives measured.')
