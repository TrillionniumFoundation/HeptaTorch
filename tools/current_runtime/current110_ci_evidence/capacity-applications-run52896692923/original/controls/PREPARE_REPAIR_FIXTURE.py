#!/usr/bin/env python3
"""Copy only exact pinned control inputs into an isolated regression fixture."""
import hashlib,json
from pathlib import Path
BASE=Path('/workspace/heptatorch-precision-capacity-applications-v2/final/prepared')
REPAIR=Path('/workspace/heptatorch-precision-capacity-sgd-failure-v1/repair/prepared')
ROOT=Path('/dev/shm/heptatorch-precision-capacity-sgd-failure-v1')
OUT=ROOT/'test-repo'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 OUT.mkdir(exist_ok=False);rows=[]
 def put(name,raw,source):
  path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('xb')as f:f.write(raw)
  assert path.read_bytes()==raw
  rows.append(dict(name=name,source=str(source),**pin(raw)))
 def choose(name):
  path=REPAIR/name
  if not path.exists():path=BASE/name
  return path
 names={n:'tools/current_runtime/'+n for n in('current110_capacity_api112.py','current110_capacity_copy_fixed.py','current110_capacity_sgd_lifecycle.py','current110_capacity_apps_ci.py','current110_capacity_apps_collect.py')}
 for n in('TRANSITION.py','CI_ADMISSION.py','FACTORY.py','CI_BRIDGE.py','SGD_RUN.py','SGD_RUN_WHOLE_INVERSE.json'):names[n]='tools/current_runtime/current110_capacity_apps/'+n
 for n in('APPLICATION_ASSETS.json','COPY_FIXED_FROZEN_INPUTS.json','DECLARATION_FIXTURE.json','FIXTURE_IDENTITY.json','test_applications.py','WORKFLOW_WHOLE_INVERSE.json','ORIGINAL_OUTER_BLOCK_RELATION.json','COLLECTOR_WHOLE_RELATION.json','ORIGINAL_COMPUTATION_AND_POPULATIONS.json','SGD_WORKER_BRIDGE_REPAIR.json'):names[n]='tests/current110_capacity_apps/'+n
 for path in (BASE/'inverses').iterdir():names[path.relative_to(BASE).as_posix()]='tests/current110_capacity_apps/'+path.relative_to(BASE).as_posix()
 names['current110-capacity-applications.yml']='.github/workflows/current110-capacity-applications.yml'
 for name,dest in names.items():
  path=choose(name);put(dest,path.read_bytes(),path)
 integ=Path('/workspace/heptatorch-precision-capacity-integration-v2/prepared')
 for name,dest in [('current110_capacity_ci.py','tools/current_runtime/current110_capacity_ci.py'),('current110-capacity.yml','.github/workflows/current110-capacity.yml')]:
  put(dest,(integ/name).read_bytes(),integ/name)
 manifest=json.loads(choose('APPLICATION_ASSETS.json').read_bytes())
 frozen=json.loads(choose('COPY_FIXED_FROZEN_INPUTS.json').read_bytes())
 inputs={}
 for family in('api112','sgd-lifecycle'):inputs.update(manifest['original'][family])
 for row in frozen['original'].values():inputs[row['path']]={k:row[k]for k in('bytes','sha256')}
 cached=json.loads((ROOT/'LOCAL_ORIGINAL_FIXTURE_LOCATIONS.json').read_bytes())
 for name,identity in inputs.items():
  path=Path(cached[name])if name in cached else ROOT/'git-inputs'/name
  raw=path.read_bytes();assert pin(raw)==identity,(name,pin(raw),identity)
  put(name,raw,path)
 report=dict(schema='r56.capacity-sgd-repair.exact-local-control-fixture.v1',files=rows,file_count=len(rows),original_pinned_inputs=len(inputs),total_bytes=sum(r['bytes']for r in rows),source110_copied=False,native_executed=False)
 with (ROOT/'TEST_FIXTURE_INPUTS.json').open('xb')as f:f.write(enc(report))
 print(json.dumps({k:report[k]for k in('file_count','original_pinned_inputs','total_bytes','source110_copied','native_executed')},sort_keys=True))
if __name__=='__main__':main()
