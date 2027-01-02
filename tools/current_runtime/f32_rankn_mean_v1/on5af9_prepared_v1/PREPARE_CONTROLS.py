import ast,hashlib,json,os,sys
from pathlib import Path
q=json.load(sys.stdin);r=Path(q['root'])
assert not r.exists()
r.mkdir(parents=True);(r/'controls').mkdir()
for x in q['files']:
 b=x['raw'].encode();assert len(b)==x['pin']['bytes'] and hashlib.sha256(b).hexdigest()==x['pin']['sha256']
 p=r/x['path'];assert not p.exists()
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 if p.suffix=='.py':ast.parse(b)
report={'status':'PASS_CREATE_ONLY_EXACT_CONTROLS_AST','root':str(r),'files':[{'path':x['path'],'pin':x['pin']} for x in q['files']],'native_HIA_VM_Torch_executed':False}
(r/'PREPARATION_REPORT.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report))
