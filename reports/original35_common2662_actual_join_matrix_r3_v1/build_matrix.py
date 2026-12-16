"""Freeze complete observations without claiming a whole35 qualification."""
import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def read(n):return json.loads((D/n).read_bytes())
def unwrap(r):return r.get('structuredContent') or json.loads(r['content'][0]['text'])
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def terminal(r):
 s=r['status'];assert s['state']=='succeeded' and s['exit_code']==0 and s['output_complete'] and s['output_durable'] and not s['timed_out']
 chunks=r.get('chunks',[r.get('streams')])
 for channel in ('stdout','stderr'):
  offset=0
  for c in chunks:
   v=c[channel];b=bytes.fromhex(v['bytes_hex']);assert v['offset']==offset and v['next_offset']==offset+len(b) and b.decode()==v['text'];offset=v['next_offset']
  assert v['eof'] and offset==v['size']==s['log_bytes'][channel]['seen']==s['log_bytes'][channel]['stored'] and s['log_synced'][channel] and not s['log_truncated'][channel] and s['log_errors'][channel] is None
 return s
contract=read('fixed-original35-contract.json');raw=Path('/workspace/scratch/26f138161a0c/original35_coordinator_basis_562b4c.py').read_bytes()[:-1]
assert identity(raw)==dict(bytes=120839,sha256='ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618')
ordered=next(ast.literal_eval(n.value) for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='GROUPS' for t in n.targets))
assert list(ordered)==[r['name'] for r in contract['groups']] and sum(r['cases'] for r in contract['groups'])==16365
(D/'original-coordinator.py').write_bytes(raw)
five_raw=Path('/workspace/scratch/26f138161a0c/root_five2662_complete_outer_observations.json').read_bytes();(D/'actual-five-controller-observations.json').write_bytes(five_raw)
controllers={k:terminal(dict(status=unwrap(v['status']),streams=unwrap(v['output']))) for k,v in json.loads(five_raw).items()}
controllers.update({k:terminal(v) for k,v in read('actual-extra-controller-observations.json').items()})
observed={x['family']:x for x in read('actual-six-observations.json')['observations'] if x['family']!='typed_index_select'};observed['typed_index_select']=read('actual-typed-recovery-observation.json')
active=read('actual-active-controller-observations.json');at=active.pop('observed_at_utc');assert all(x['state']=='running' for x in active.values())
shared=read('shared-relations.json');rows=[]
for r in contract['groups']:
 r=dict(r);name=r['name'];r.update(status='CURRENT_IMAGE_GATE_NOT_OBSERVED',all35_joined=False,previous_image_PASS_transferred=False,shared_reference_requirements=[k for k,v in shared.items() if name in v['consumers']])
 if name in observed:
  x=observed[name]
  for kind in ('native','pure','suite'):
   s=x['reports'][kind]['summary'];assert s['status'].startswith('PASS') and s['source_sha256']==SOURCE and s['native_sha256']==IMAGE
  r.update(status='STANDALONE_NATIVE_AND_INDEPENDENT_PURE_PASS',evidence=x,controller=controllers[name])
 elif name=='current35':
  x=read('actual-current35-native-observation.json');s=x['summary'];assert s['status']=='PASS' and s['cases']==35 and s['positive_controls']==4 and s['negative_controls']==18 and s['source_sha256']==SOURCE and s['native_sha256']==IMAGE
  r.update(status='WHOLE_NATIVE_GATE_PASS_INDEPENDENT_PURE_ACTIVE',native_evidence=x,native_controller=controllers[name],active_pure=active['current35_pure'])
 elif {'f64_48':'f64','public_f64_logical192':'public192'}.get(name,name) in active:r.update(status='CURRENT_ACTUAL_SUITE_ACTIVE',controller=active[{'f64_48':'f64','public_f64_logical192':'public192'}.get(name,name)])
 if name=='generator131':r['additional_required_builds']=['current_ABI_probe','reordered_ABI_probe','entropy_tool_build','stack_build']
 rows.append(r)
totals={}
for r in rows:
 t=totals.setdefault(r['status'],dict(groups=0,cases=0));t['groups']+=1;t['cases']+=r['cases']
assert totals=={'CURRENT_IMAGE_GATE_NOT_OBSERVED':dict(groups=20,cases=4190),'WHOLE_NATIVE_GATE_PASS_INDEPENDENT_PURE_ACTIVE':dict(groups=1,cases=35),'CURRENT_ACTUAL_SUITE_ACTIVE':dict(groups=8,cases=8947),'STANDALONE_NATIVE_AND_INDEPENDENT_PURE_PASS':dict(groups=6,cases=3193)}
x=dict(schema='heptatorch.original35.common2662.actual-join-matrix.r3.v1',status='HOLD_FULL35_ACTUAL_COORDINATOR_JOIN_NOT_EXECUTED',observed_at_utc=at,source_sha256=SOURCE,native_sha256=IMAGE,original_coordinator=identity(raw),groups=rows,groups_total=35,cases_total=16365,totals=totals,shared_actual_reference_relations=shared,outside_denominator=['mandatory_f64_view1124','AD597','rounding_and_math','unary15_extra'],all35_qualified=False,all35_actual_coordinator_executed=False,full_pytorch_rewrite_complete=False,default_runtime_promoted=False,full_project_status='HOLD')
(D/'matrix.json').write_bytes(encoded(x));print(json.dumps(dict(status=x['status'],totals=totals,matrix=identity((D/'matrix.json').read_bytes()))))
