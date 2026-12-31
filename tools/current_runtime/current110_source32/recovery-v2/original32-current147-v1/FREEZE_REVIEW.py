"""Whole-byte checkpoint of original32 preparation and actual machine-only checks."""
import ast,difflib,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(x,m):
 if not x:raise AssertionError(m)
def same(name,b):
 p=R/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable review '+name)
 else:
  with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole review readback');return dict(path=str(p),**pin(b))
def inverse(before,after):
 old=before.splitlines(keepends=True);new=after.splitlines(keepends=True)
 raw=before;edits=[];offset_delta=0
 for kind,a,b,c,d in difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes():
  if kind=='equal':continue
  start=sum(map(len,old[:a]))+offset_delta;x=b''.join(old[a:b]);y=b''.join(new[c:d])
  prior=raw;need(raw[start:start+len(x)]==x,'whole forward unique position')
  raw=raw[:start]+y+raw[start+len(x):]
  edits.append(dict(offset=start,old=x.decode(),new=y.decode(),before=pin(prior),after=pin(raw)))
  offset_delta+=len(y)-len(x)
 need(raw==after,'whole new source')
 for e in reversed(edits):
  at=e['offset'];x=e['old'].encode();y=e['new'].encode()
  need(pin(raw)==e['after']and raw[at:at+len(y)]==y,'reverse entire successor')
  raw=raw[:at]+x+raw[at+len(y):];need(pin(raw)==e['before'],'reverse entire predecessor')
 need(raw==before,'entire inverse')
 return dict(schema='heptatorch.current110.original32.whole-position-inverse.v1',
  before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),
  edits=edits,whole_forward_and_reverse_checked=True)

changes=[]
for before,after in [('history/draft1/CI_MACHINE_BINDING.body.py','CI_MACHINE_BINDING.body.py'),
 ('prepared/CI_MACHINE_BINDING.py','prepared-v2/CI_MACHINE_BINDING.py'),
 ('prepared/SOURCE_COLD_BINDING.py','prepared-v2/SOURCE_COLD_BINDING.py'),
 ('prepared/EXECUTOR.source147.py','prepared-v2/EXECUTOR.source147.py'),
 ('prepared/RUN_ORIGINAL32.py','prepared-v2/RUN_ORIGINAL32.py')]:
 a=(R/before).read_bytes();b=(R/after).read_bytes();v=inverse(a,b)
 p=same('review/'+Path(after).name+'.v1-to-v2.inverse.json',enc(v))
 changes.append(dict(before_path=before,after_path=after,whole_inverse=p,edits=len(v['edits'])))

machine=json.loads((R/'machine-archive-replay-v1/REPORT.json').read_bytes())
exact=json.loads((R/'original30-exact-machine-actual-v1/REPORT.json').read_bytes())
prepared=json.loads((R/'PREPARED_CHECKS.actual.json').read_bytes())
need(machine['status']=='PASS_COMPLETE_RECORDED_CI_MACHINE_AND_LATE_FAULT_REGRESSIONS_ONLY','actual machine success')
need(exact['status']=='PASS_EXACT_ORIGINAL30_MACHINE_REGRESSION_ONLY','actual exact original30 success')
need(prepared['status']=='PASS_PREPARED_SCOPE_ONLY'and len(prepared['checks'])==29,'all29 actual prepared checks')
for value in(machine,exact):
 need(value['full_SOURCE_admission']is None and value['original32_qualification']is None
      and value['native_or_compiler_or_model_started']is False,'precise actual scope')
 need(value['original32_resource_unchanged']==dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648),'original32 resource remains unchanged')
need(exact['controls'][0]['mutation_algorithm_unchanged']and exact['controls'][0]['status']=='PASS_EXPECTED_ORIGINAL_REFUSAL','exact unchanged mutation and predicate')
need(exact['controls'][0]['after_path_bytes']-exact['controls'][0]['before_path_bytes']==8,'original30 single plus8')
for name in ('SOURCE_COLD_BINDING.py','EXECUTOR.source147.py','RUN_ORIGINAL32.py','CI_MACHINE_BINDING.py'):
 ast.parse((R/'prepared-v2'/name).read_bytes())
review=dict(schema='heptatorch.current110.source147.original32.complete-preparation-review.v1',
 status='PASS_PREPARATION_AND_COMPLETE_MACHINE_REGRESSIONS_ONLY',
 actual_prepared_checks=29,actual_machine_controls=len(machine['controls']),actual_exact_original30_controls=1,
 source_binder_inverse_edits=33,executor_inverse_edits=6,caller_inverse_edits=5,
 draft1_to_v2_whole_inverses=changes,
 whole_original_plan=dict(bytes=9232,sha256='996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b'),
 original_plan_controls=32,original32_resource=dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648),
 source_resource=dict(cpu_seconds=180,outer_timeout_seconds=420,memory_max_bytes=2147483648),
 actual_machine_replay=dict(**pin((R/'machine-archive-replay-v1/REPORT.json').read_bytes()),elapsed_seconds=machine['elapsed_seconds'],cpu_seconds=machine['cpu_seconds']),
 actual_original30=dict(**pin((R/'original30-exact-machine-actual-v1/REPORT.json').read_bytes()),elapsed_seconds=exact['elapsed_seconds'],cpu_seconds=exact['cpu_seconds']),
 source147_execution='launch_unknown_and_retirement_unknown_without_authoritative_fence',
 original_SOURCE_launch_replayed=False,full_SOURCE_admission=None,original32_qualification=None,
 ready_requests=False,
 remaining_dependencies=[
  'Genuine complete SOURCE147 terminal success and all exact current reports; the existing launch is still unknown and must not be replayed.',
  'Explicit bounded archive/local-input reader or create-only transport for archived CI runner paths; no old runner path is presumed to exist on ai395.',
  'Source-contract/ready factory binding actual SOURCE and exact archive mapping, followed by the whole original32 caller under unchanged budgets.'
 ],
 public_claim_scope='No full SOURCE, original32, numerical or full PyTorch qualification is granted by these preparation and readonly-machine controls.')
same('REVIEW.json',enc(review))
print(json.dumps(dict(status=review['status'],review=pin(enc(review)),whole_draft_inverses=len(changes))))
