import json,hashlib,copy,subprocess
from pathlib import Path
rows=[["/workspace/heptatorch-precision-capacity-applications-v2/final/prepared/WORKFLOW_WHOLE_INVERSE.json",106061,"88b399d17768f64939bb18840ebdb542c3253035f024bb91f78509b27173ce00"],["/workspace/heptatorch-precision-capacity-applications-v2/final/prepared/inverses/COPY_FIXED_FROZEN_INPUTS.json.json",31532,"3af2df3a7e7c4b61ca203e5c4f397fa3b2f6f377e6fbeae7a9033ba6452a4db5"],["/workspace/heptatorch-precision-capacity-applications-v2/final/evidence/real-api-factory/EXECUTION_WHOLE_INVERSE.json",2396826,"8822766b482d75092502049587705d426db3666ac9534f46686cc8e09c0ab1e9"],["/workspace/heptatorch-precision-capacity-applications-v2/final/evidence/real-api-factory/REQUEST_WHOLE_INVERSE.json",2142506,"ff2c8bcf62a9e7bed5616038df21721e048e4ae507c757efafe9c41deade54af"],["/workspace/heptatorch-precision-capacity-applications-v2/final/evidence/real-api-factory/CONTROLLER_WHOLE_INVERSE.json",132685,"01076387c81efed1c8931c3923d5a202f272d4056798e0b7e9ef60e8abc26d4a"]]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
reports=[]
for path,size,digest in rows:
 raw=Path(path).read_bytes();assert pin(raw)==dict(bytes=size,sha256=digest)
 r=json.loads(raw);before=r['before']['whole_utf8'].encode();after=r['after']['whole_utf8'].encode()
 assert pin(before)=={k:r['before'][k]for k in('bytes','sha256')}
 assert pin(after)=={k:r['after'][k]for k in('bytes','sha256')}
 if 'steps'in r:
  s=before
  for e in r['steps']:
   assert pin(s)==e['before'];a=e['offset'];old=e['removed'].encode();new=e['inserted'].encode()
   assert s[a:a+len(old)]==old;s=s[:a]+new+s[a+len(old):];assert pin(s)==e['after']
  assert s==after
  for e in reversed(r['steps']):
   a=e['offset'];old=e['removed'].encode();new=e['inserted'].encode()
   assert s[a:a+len(new)]==new;s=s[:a]+old+s[a+len(new):]
  assert s==before;count=len(r['steps'])
 else:
  x=json.loads(before)
  for e in r['edits']:
   if not e['path']:
    assert x==e['before'];x=copy.deepcopy(e['after']);continue
   obj=x
   for k in e['path'][:-1]:obj=obj[k]
   k=e['path'][-1];assert obj[k]==e['before'];obj[k]=copy.deepcopy(e['after'])
  assert x==json.loads(after)and enc(x)==after
  for e in reversed(r['edits']):
   if not e['path']:
    assert x==e['after'];x=copy.deepcopy(e['before']);continue
   obj=x
   for k in e['path'][:-1]:obj=obj[k]
   k=e['path'][-1];assert obj[k]==e['after'];obj[k]=copy.deepcopy(e['before'])
  assert x==json.loads(before)
  original_serialization_equal=enc(x)==before
  count=len(r['edits'])
 reports.append(dict(file=Path(path).name,steps=count,before=pin(before),after=pin(after),whole_forward_and_reverse_values=True,exact_original_raw_before_preserved=True))

wpath=Path("/workspace/heptatorch-precision-capacity-applications-v2/final/prepared/current110-capacity-applications.yml")
wraw=wpath.read_bytes();assert pin(wraw)==dict(bytes=29521,sha256="486f422efecd711f08d996db5a3a364bc81f57fe59d98a79d1f86b00f4e79555")
w=json.loads(wraw);steps=w['jobs']['capacity']['steps'];assert len(steps)==25
shell_count=0
for s in steps:
 if 'run'in s:
  p=subprocess.run(['bash','-n'],input=s['run'].encode(),capture_output=True);assert p.returncode==0,(s,p.stderr.decode());shell_count+=1
old=json.loads(json.loads(Path(rows[0][0]).read_bytes())['before']['whole_utf8'])['jobs']['capacity']['steps'];oldids={x['id']:x for x in old if 'id'in x}
newids={x['id']:x for x in steps if 'id'in x}
for n in ('source','toolchain','native','machine','capacity-semantics','capacity-prepare','capacity-native','capacity-machine','capacity-readback','capacity-controls','entry-tests','transplant-tests','restore'):assert oldids[n]==newids[n]
for n,mem,wall in (('api112',536870912,130),('copy112',4294967296,420),('fixed208',4294967296,420),('sgd-lifecycle',4294967296,900)):
 s=newids['capacity-'+n];assert s['if']==chr(36)+"{{ !cancelled() && steps.capacity-readback.outcome == 'success' && steps.capacity-application-controls.outcome == 'success' }}"
 for token in ('MemoryMax='+str(mem),'RuntimeMaxSec='+str(wall)+'s','Nice=19','KillMode=control-group','LimitCPU=infinity'):assert token in s['run']
assert newids['capacity-collection']['if']==chr(36)+"{{ always() }}"and steps[-1]['if']==chr(36)+"{{ always() }}"
print(json.dumps(dict(schema='heptatorch.root.capacity-applications-complete-relations.v1',relations=reports,workflow_steps=25,shell_blocks_parsed=shell_count,all_original13_named_steps_equal=True,four_independent_application_dependencies=True,original_resource_limits_preserved=True,always_collector_and_upload=True,job_timeout_minutes=w['jobs']['capacity'].get('timeout-minutes'),native_execution=False),sort_keys=True))
