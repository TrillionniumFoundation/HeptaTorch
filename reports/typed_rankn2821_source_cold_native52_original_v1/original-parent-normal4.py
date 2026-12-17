#!/usr/bin/env python3
import sys,json,hashlib,importlib.util
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
R=Path("/tmp/heptatorch-typed-rankn2821-r3-v1");S=R/'probe52-source-v1';OUT=R/'parent-combined2806-normal4-v1';OUT.mkdir(exist_ok=False)
raw=(S/'source-index.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=="a4616fba60042c9d370d1e7758ca71b3d71dcfe650089249cc68e3a11829afbe"
idx=json.loads(raw)
assert {p.relative_to(S).as_posix() for p in S.rglob('*') if p.is_file()}==set(idx['files'])|{'source-index.json'}
for n,q in idx['files'].items():
 b=(S/n).read_bytes();assert {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}==q,n
build=Path('/tmp/heptatorch-root-combined2806-v1/paired-v1/native-first')
assert hashlib.sha256((build/'runtime.hepta').read_bytes()).hexdigest()=='5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e'
assert hashlib.sha256((build/'heptatorch').read_bytes()).hexdigest()=='94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac'
sp=importlib.util.spec_from_file_location('typed_rankn_original_whole_observer',S/'probe.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
plan=json.loads((S/'cases.json').read_bytes());wire=m.G.module('protocol');memory=m.G.module('memory');life=m.G.module('lifetime');rows=[]
for i in [0,1,26,27]:
 row=m.case(build/'heptatorch',OUT/('%02d'%i),wire,memory,life,plan['cases'][i]);rows.append(row);print(json.dumps({'name':row['name'],'status':row['status'],'observed_matmul_status':row.get('observed_matmul_status'),'error':row['error']}),flush=True)
report={'schema':'heptatorch.typed-rankn-matmul-parent-normal4-observation.v1','status':'RECORDED_ORIGINAL_COMBINED2806_NORMAL4','rows':rows,'cases':4,'failed':sum(x['status']!='PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER' for x in rows),'matmul_statuses':[x.get('observed_matmul_status') for x in rows],'native_exit_codes':[x.get('native_exit_code') for x in rows],'new_source_run':False,'native_expected_success_qualification':False,'Torch_executed':False}
(OUT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='rows'}),flush=True)
raise SystemExit(0 if all(x.get('observed_matmul_status')==7 and x.get('native_exit_code')==0 for x in rows) else 1)
