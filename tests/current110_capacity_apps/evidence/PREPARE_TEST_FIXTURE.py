import hashlib,json
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-precision-capacity-applications-v2')
OUT=ROOT/'prepared'
REPO=Path('/home/runner/work/HeptaTorch/HeptaTorch')
INTEGRATION=Path('/workspace/heptatorch-precision-capacity-integration-v2/prepared')
SGD=Path('/workspace/heptatorch-numeric-child-shadow-fix-v1/repo')
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():
  assert path.read_bytes()==raw,(str(path),'existing fixture differs');return
 with path.open('xb')as f:f.write(raw)
 assert path.read_bytes()==raw
fixture=dict(schema='heptatorch.capacity-applications.actual-declaration-fixture.v2',scope='local pure declaration checks; no application execution',original_genuine_CI_run='52890534942',original_head='e87b1aa09c82c3008b2cc6cc9624d9a6e54caed8',source_lock=json.loads((ROOT/'real-api-factory/SOURCE_LOCK.json').read_bytes()),actual_lock=json.loads((ROOT/'LOCAL_ENDPOINT_ACTUAL.v2.json').read_bytes())['actual'],request=json.loads((ROOT/'real-api-factory/REQUEST.ready.json').read_bytes()))
raw=enc(fixture);put(OUT/'DECLARATION_FIXTURE.json',raw)
put(OUT/'FIXTURE_IDENTITY.json',enc(dict(declaration_fixture=pin(raw),scope=fixture['scope'],source_files={n:pin((ROOT/n).read_bytes())for n in('LOCAL_ENDPOINT_ACTUAL.v2.json','LOCAL_API_FACTORY_ACTUAL.json','real-api-factory/SOURCE_LOCK.json','real-api-factory/REQUEST.ready.json')})))
put(OUT/'test_applications.py',(ROOT/'test_applications.py').read_bytes())
names={n:'tools/current_runtime/'+n for n in('current110_capacity_api112.py','current110_capacity_copy_fixed.py','current110_capacity_sgd_lifecycle.py','current110_capacity_apps_ci.py','current110_capacity_apps_collect.py')}
for n in('TRANSITION.py','CI_ADMISSION.py','FACTORY.py','CI_BRIDGE.py'):names[n]='tools/current_runtime/current110_capacity_apps/'+n
for n in('APPLICATION_ASSETS.json','COPY_FIXED_FROZEN_INPUTS.json','DECLARATION_FIXTURE.json','FIXTURE_IDENTITY.json','test_applications.py','WORKFLOW_WHOLE_INVERSE.json','ORIGINAL_OUTER_BLOCK_RELATION.json','COLLECTOR_WHOLE_RELATION.json','ORIGINAL_COMPUTATION_AND_POPULATIONS.json'):names[n]='tests/current110_capacity_apps/'+n
for p in(OUT/'inverses').iterdir():names[p.relative_to(OUT).as_posix()]='tests/current110_capacity_apps/'+p.relative_to(OUT).as_posix()
names['current110-capacity-applications.yml']='.github/workflows/current110-capacity-applications.yml'
for n,path in names.items():put(REPO/path,(OUT/n).read_bytes())
put(REPO/'.github/workflows/current110-capacity.yml',(INTEGRATION/'current110-capacity.yml').read_bytes())
manifest=json.loads((OUT/'APPLICATION_ASSETS.json').read_bytes())
for name,identity in manifest['original']['sgd-lifecycle'].items():
 raw=(SGD/name).read_bytes();assert pin(raw)==identity;put(REPO/name,raw)
print(json.dumps(dict(new_paths=len(names),original_SGD_inputs=len(manifest['original']['sgd-lifecycle']),fixture=pin((OUT/'DECLARATION_FIXTURE.json').read_bytes())),sort_keys=True))
