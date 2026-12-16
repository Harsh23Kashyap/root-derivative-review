from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parents[1]
for seal in ['STUDY_FREEZE.json','SCIENTIFIC_SEAL.json']:
 d=json.loads((r/seal).read_text());d=d.get('files',d)
 for name,h in d.items():
  assert hashlib.sha256((r/name).read_bytes()).hexdigest()==h,name
rows=json.loads((r/'first-results/cases.json').read_text())
assert len(rows)==1920
assert (r/'site/cases.json').read_bytes()==(r/'first-results/cases.json').read_bytes()
assert sum(x['outcomes']['condition']['failed'] for x in rows)==590
assert sum(x['outcomes']['residual']['failed'] for x in rows)==730
assert sum(x['outcomes']['stable64']['failed'] for x in rows)==0
assert json.loads((r/'qa/arithmetic-review-independent-validation.json').read_text())['passed']
print('Frozen evidence and runtime projection verified')
