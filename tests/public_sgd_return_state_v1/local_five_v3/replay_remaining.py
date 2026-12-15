#!/usr/bin/env python3
"""Read-only complete migration replay for the remaining original captures."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
R=Path('/dev/shm/heptatorch_native_public_state_migration_v2')
W=R/'run_one_bounded.py'
assert hashlib.sha256(W.read_bytes()).hexdigest()=='84db3030ff190acbc6247c111e87d4f8068004538f81e8078b69a9b1609b22b9'
root=R/'pure-batch2-to5-v1';root.mkdir(exist_ok=False)
rows=[]
for i in (2,3,4,5):
 directory=R/'restored-original-actual'/('case-'+str(i))if i<5 else R/'case5-bounded-native-v1'
 output=R/('pure-case'+str(i)+'-v1')
 argv=[sys.executable,'-I','-S','-B',str(W),'--phase','pure','--index',str(i),
       '--package',str(R/'repository/tests/public_sgd_owned_state_v1'),
       '--binary','/workspace/scratch/96be4b2d4f31/root_cat4_actual_v308/extracted/runner-temp/successor2044-cat4-ci/cold/native/heptatorch',
       '--reference',str(R/'original-official-five/observations.json'),'--directory',str(directory),'--output',str(output)]
 before=time.monotonic()
 with (root/(str(i)+'.stdout')).open('xb')as stdout,(root/(str(i)+'.stderr')).open('xb')as stderr:
  child=subprocess.Popen(argv,stdout=stdout,stderr=stderr,env={'PATH':'','PYTHONDONTWRITEBYTECODE':'1'})
  first=dict(index=i,argv=argv,pid=child.pid,status='STARTED',native_executed=False,Torch_executed=False)
  (root/(str(i)+'.first.json')).write_text(json.dumps(first,sort_keys=True,indent=2)+'\n')
  result=child.wait()
 row=dict(first,exit_code=result,elapsed_seconds=time.monotonic()-before,stdout_eof=True,stderr_eof=True,status='TERMINAL')
 for name in ('stdout','stderr'):
  raw=(root/(str(i)+'.'+name)).read_bytes();row[name]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),text=raw.decode())
 (root/(str(i)+'.terminal.json')).write_text(json.dumps(row,sort_keys=True,indent=2)+'\n')
 rows.append(row);print(json.dumps(row,sort_keys=True),flush=True)
 if result!=0:raise SystemExit(result)
(root/'report.json').write_text(json.dumps(dict(status='PASS_ALL_FOUR_COMPLETE_PURE_REPLAYS',indices=[2,3,4,5],rows=rows,native_executed=False,Torch_executed=False),sort_keys=True,indent=2)+'\n')
