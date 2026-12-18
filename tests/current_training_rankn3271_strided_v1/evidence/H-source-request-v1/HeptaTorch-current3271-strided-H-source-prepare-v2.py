from pathlib import Path
import ast,hashlib,json

ROOT=Path('/tmp/HeptaTorch-current-training-rankn3271-strided-source-v1')
OLD=Path('/tmp/HeptaTorch-current-training-union-gate-source-v1/H_source_request_v2.py')
OUT=Path('/tmp/HeptaTorch-current3271-strided-H-source-request-v1')
NS='tests/current_training_rankn3271_strided_v1'
REF='52ff107fe85498d6fd469893dd0dceaeba750a64'
SHARED='f9a618844d7d18ad715d2a762a47c34dd155e62d'
ADMISSION='fd8ba1f226e2c2d3d9160cdfd5cc380c767915cd'
BASE='/tmp/HeptaTorch-current3271-strided56-source-v1'
REPOSITORY='/tmp/HeptaTorch-current3151-strided56-warning-source-v2/repository'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
old=OLD.read_text();tree=ast.parse(old);segments={}
for n in tree.body:
 if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
  segments[n.targets[0].id]=(n,ast.get_source_segment(old,n))
spec=json.loads(ast.literal_eval(segments['SPEC'][0].value.args[0]))
controller=ast.literal_eval(segments['CONTROLLER'][0].value)
original_controller=controller
controller_edits=[('/tmp/HeptaTorch-current3168-strided56-source-v1',BASE,2),('tests/current_training_union_strided_v1','tests/current_training_rankn3271_strided_v1',1)]
for before,after,count in controller_edits:
 assert controller.count(before)==count,(before,controller.count(before),count)
 controller=controller.replace(before,after)
back=controller
for before,after,count in reversed(controller_edits):
 assert back.count(after)==count;(back:=back.replace(after,before))
assert back==original_controller
old_rows={x['path']:x for x in spec['sources']}
raw_report=(ROOT/'actual-source-v1/consumer-source/report.json').read_bytes()
actual=json.loads(raw_report)['source_files'];rows=[];newrows=[]
for path,identity in sorted(actual.items()):
 name=str(Path(path).relative_to(ROOT/'repository'))
 raw=(ROOT/'repository'/name).read_bytes();assert pin(raw)==identity
 if name.startswith(NS+'/'):ref=REF;newrows.append(name)
 elif name.startswith('tests/training_rankn3271_shared_v1/'):ref=SHARED;newrows.append(name)
 elif name.startswith('tests/training_rankn3271_native_v1/'):ref=ADMISSION;newrows.append(name)
 else:
  assert name in old_rows,name
  assert {k:old_rows[name][k] for k in ('bytes','sha256')}==identity,name
  ref=old_rows[name].get('ref')
 rows.append(dict(path=name,ref=ref,**identity))
assert len(rows)==278 and len(newrows)==25
spec=dict(base=BASE,repository=REPOSITORY,sources=rows,controller_pin=pin(controller.encode()),candidate_roots=spec['candidate_roots'])
edits=[(segments['SPEC'][1],'SPEC=json.loads('+json.dumps(json.dumps(spec,separators=(',',':')))+')',1),(segments['CONTROLLER'][1],'CONTROLLER='+json.dumps(controller),1),('heptatorch.current3168.strided56','heptatorch.training-rankn3271.strided56',2),('==568','==278',2),('str(ROOT/"tests/current3168_native_v1/check.py")','str(ROOT/"tests/training_rankn3271_shared_v1/check.py")',1),('str(BASE/"shared-source-preflight")','str(BASE/"shared-source-preflight.json")',1),('str(ROOT/"tests/current_training_union_strided_v1/','str(ROOT/"tests/current_training_rankn3271_strided_v1/',4)]
source=old
for before,after,count in edits:
 assert source.count(before)==count,(before[:100],source.count(before),count)
 source=source.replace(before,after)
back=source
for before,after,count in reversed(edits):
 assert back.count(after)==count,(after[:100],back.count(after),count)
 back=back.replace(after,before)
assert back==old
compile(source,'current3271-strided-source-bootstrap','exec',dont_inherit=True,optimize=0)
compile(controller,'current3271-original-reference-control','exec',dont_inherit=True,optimize=0)
OUT.mkdir(exist_ok=False)
(OUT/'basis-H-source-request.py').write_bytes(OLD.read_bytes())
(OUT/'bootstrap.py').write_text(source)
(OUT/'reference-controller.py').write_text(controller)
save(OUT/'whole-inverse.json',dict(schema='heptatorch.training-rankn3271.strided56.complete-H-source-bootstrap-inverse.v1',original=pin(old.encode()),successor=pin(source.encode()),edits=[dict(before=a,after=b,count=c) for a,b,c in edits],whole_original_source_restored=True,original_reference_controller=pin(original_controller.encode()),reference_controller=pin(controller.encode()),reference_controller_edits=[dict(before=a,after=b,count=c) for a,b,c in controller_edits],whole_reference_controller_restored=True,all_original_resource_and_process_predicates_unchanged=True))
save(OUT/'source-plan.json',dict(schema='heptatorch.training-rankn3271.strided56.H-source-plan.v1',source_count=278,new_sources=newrows,all_sources=rows,reference_repository=REPOSITORY,reference='/tmp/HeptaTorch-current3151-strided56-reference-v2/reference',source_only=True,physical_reference_will_be_read=True,reference_recollected=False,native_executed=False))
request=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-'],cwd='/tmp',env={},stdin=source,idempotency_key='heptatorch-current3271-strided56-source-fullreference-v1-20261216',cpu_quota_percent=100,memory_max_bytes=4<<30,nice=10,timeout_seconds=1200)
assert len(request['stdin'].encode())<(1<<20)
save(OUT/'request.json',request)
save(OUT/'preparation.json',dict(status='PASS_COMPLETE_SOURCE_AND_CONTROLLER_INVERSES_AND_COMPILE',old_source=pin(old.encode()),new_source=pin(source.encode()),controller=pin(controller.encode()),sources=len(rows),new_materializations=len(newrows),actual_H_execution=False,actual_native_execution=False,actual_Torch_execution=False))
print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_REQUEST_PREPARATION',root=str(OUT),source=pin(source.encode()),sources=len(rows),new_sources=len(newrows))))
