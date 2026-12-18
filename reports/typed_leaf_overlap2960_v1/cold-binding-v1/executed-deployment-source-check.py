#!/usr/bin/env python3
"""Pure source and complete capsule readback, without executing archived code."""
from pathlib import Path
import ast,json,hashlib,base64,gzip,tarfile,io,stat
r=Path(__file__).resolve().parent
s=(r/'deploy-cold2960.py').read_bytes();p=json.loads((r/'deployment-source-inverse.json').read_bytes());ast.parse(s)
assert {'bytes':len(s),'sha256':hashlib.sha256(s).hexdigest()}=={k:p['derived'][k] for k in ('bytes','sha256')}
q=s.decode()
for e in reversed(p['edits']):
 assert q.count(e['after'])==e['count'];q=q.replace(e['after'],e['before'])
assert len(q.encode())==p['original']['bytes'] and hashlib.sha256(q.encode()).hexdigest()==p['original']['sha256']
a=ast.parse(q);b=ast.parse(s)
fa={n.name:ast.dump(n,include_attributes=False) for n in a.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))};fb={n.name:ast.dump(n,include_attributes=False) for n in b.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
assert set(fa)==set(fb) and [k for k in fa if fa[k]!=fb[k]]==['main']
for path in (r/'repository').rglob('*.py'):ast.parse(path.read_bytes())
payload=json.loads((r/'deployment-payload.json').read_bytes());packed=base64.b64decode(payload['capsule'],validate=True);assert {'bytes':len(packed),'sha256':hashlib.sha256(packed).hexdigest()}==payload['manifest']['archive']
with tarfile.open(fileobj=io.BytesIO(gzip.decompress(packed)),mode='r:') as tar:
 ms=tar.getmembers();assert len(ms)==len({m.name for m in ms})==6 and {m.name for m in ms}==set(payload['manifest']['files'])
 for m in ms:
  raw=tar.extractfile(m).read();assert m.isfile() and {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'mode':m.mode}==payload['manifest']['files'][m.name];assert raw==(r/'repository'/m.name).read_bytes()
base=Path('/dev/shm/heptatorch-typed-overlap2954-custody-c10d-v2/offhost-originals-v1/readback-v1/files/current-root')
for rel,row in payload['retained'].items():
 f=base/rel;raw=f.read_bytes();assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'mode':stat.S_IMODE(f.stat().st_mode)}==row
assert len(payload['retained'])==30
report={'schema':'heptatorch.2960.deployment-source-check.v1','status':'PASS_COMPLETE_DEPLOYER_INVERSE_AND_ALL36_INPUTS','source':{'bytes':len(s),'sha256':hashlib.sha256(s).hexdigest()},'whole_deployer_inverse':True,'only_changed_function':'main','new_source_files':6,'retained_actual2954_files':30,'complete_capsule_CRC_SHA_mode_population':True,'native_or_Torch_executed':False}
(r/'deployment-source-check.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
