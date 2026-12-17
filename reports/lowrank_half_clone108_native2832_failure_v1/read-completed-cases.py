import json,hashlib
from pathlib import Path
r=Path('/data/heptatorch-native-lowrank-half-clone2832-normal108-v1/native108')
for i in (0,3,30,33):
 paths=list(r.glob('%03d-*/report.json'%i));assert len(paths)==1
 p=paths[0];raw=p.read_bytes();x=json.loads(raw)
 print(json.dumps(dict(index=i,path=str(p),complete_pin=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),status=x['status'],error=x['error'],differences=x['differences'],forward_versions=[v['version'] for v in x['forward']],seed_version=x['seed']['version'],gradient_versions=[[g['tensor']['version'] for g in t['gradients']] for t in x['rounds']]),sort_keys=True))
