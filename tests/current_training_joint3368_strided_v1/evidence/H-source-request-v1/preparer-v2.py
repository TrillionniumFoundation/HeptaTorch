from pathlib import Path
import ast,hashlib,json
R=Path('/tmp/HeptaTorch-training-joint3368-consumers-primary-v1/repository')
NS='tests/current_training_joint3368_strided_v1'
P=R/NS;E=P/'evidence/H-source-request-v1';E.mkdir(parents=True,exist_ok=True)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def put(path,b):
 if path.exists():assert path.read_bytes()==b
 else:path.write_bytes(b)
def save(path,v):put(path,(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
old_request=json.loads(Path('/tmp/HeptaTorch-joint3368-original-strided-source-request.json').read_bytes())
original=old_request['stdin'];tree=ast.parse(original);values={}
for node in tree.body:
 if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name):
  name=node.targets[0].id
  if name=='SPEC':values[name]=json.loads(ast.literal_eval(node.value.args[0]))
  elif name=='CONTROLLER':values[name]=ast.literal_eval(node.value)
old_spec=values['SPEC'];old_controller=values['CONTROLLER']
lock=json.loads((P/'source-lock.json').read_bytes())
frozen=dict(lock['frozen_sources']);frozen[NS+'/source-lock.json']=pin((P/'source-lock.json').read_bytes())
old_rows={q['path']:q for q in old_spec['sources']}
rows=[]
for path,expected in sorted(frozen.items()):
 raw=(R/path).read_bytes();assert pin(raw)==expected
 if path in old_rows:
  prior=old_rows[path];assert {k:prior[k] for k in ('bytes','sha256')}==expected;ref=prior['ref']
 elif path.startswith(NS+'/'):ref='fa53a746a54a8098f2ad30ac143c7a7e7b858fa4'
 elif path.startswith('tests/training_joint3368_shared_v1/'):ref='36bbfaeb05a6cdb79a34634e8773cddd15d6f88a'
 else:raise AssertionError('unassigned exact source '+path)
 rows.append(dict(path=path,ref=ref,**expected))
assert len(rows)==312 and len(old_rows)==278 and set(old_rows)<=set(frozen)
old_base='/tmp/HeptaTorch-current3271-strided56-source-v1';new_base='/tmp/HeptaTorch-current3368-strided56-source-v1'
old_ns='tests/current_training_rankn3271_strided_v1'
controller=old_controller
controller_edits=[]
for before,after,count in [(old_base,new_base,2),(old_ns,NS,1)]:
 assert controller.count(before)==count;controller=controller.replace(before,after);controller_edits.append(dict(before=before,after=after,count=count))
inverse=controller
for ed in reversed(controller_edits):
 assert inverse.count(ed['after'])==ed['count'];inverse=inverse.replace(ed['after'],ed['before'])
assert inverse==old_controller
spec=dict(old_spec,base=new_base,sources=rows,controller_pin=pin(controller.encode()))
spec['candidate_roots']=old_spec['candidate_roots']+['/tmp/HeptaTorch-training-joint3368-paired-H-v1/repository','/tmp/HeptaTorch-training-joint3368-regressions257-source-v1/repository']
lines=original.splitlines(keepends=True)
old_spec_line=next(x for x in lines if x.startswith('SPEC='))
old_controller_line=next(x for x in lines if x.startswith('CONTROLLER='))
new_spec_line='SPEC=json.loads('+json.dumps(json.dumps(spec,separators=(',',':')))+')\n'
new_controller_line='CONTROLLER='+json.dumps(controller)+'\n'
changes=[(old_spec_line,new_spec_line,1),(old_controller_line,new_controller_line,1),('heptatorch.training-rankn3271.strided56.','heptatorch.training-joint3368.strided56.',2),('len(SPEC["sources"])==278 and len({r["path"] for r in SPEC["sources"]})==278','len(SPEC["sources"])==312 and len({r["path"] for r in SPEC["sources"]})==312',1),('str(ROOT/"tests/training_rankn3271_shared_v1/check.py")','str(ROOT/"tests/training_joint3368_shared_v1/check.py")',1),('str(ROOT/"'+old_ns+'/','str(ROOT/"'+NS+'/',4)]
generated=original;edits=[]
for before,after,count in changes:
 assert generated.count(before)==count,(before[:80],generated.count(before),count)
 generated=generated.replace(before,after);edits.append(dict(before=before,after=after,count=count))
inverse=generated
for ed in reversed(edits):
 assert inverse.count(ed['after'])==ed['count'];inverse=inverse.replace(ed['after'],ed['before'])
assert inverse==original
compile(generated,'complete-original-source-bootstrap','exec');compile(controller,'complete-original-reference-controller','exec')
request=dict(old_request,stdin=generated,idempotency_key='heptatorch-training-joint3368-strided56-source-v1-20261216')
assert all(request[k]==old_request[k] for k in old_request if k not in ('stdin','idempotency_key'))
assert request['timeout_seconds']==1200 and request['memory_max_bytes']==4294967296 and request['cpu_quota_percent']==100
put(E/'basis-bootstrap3271.py',original.encode());put(E/'bootstrap.py',generated.encode());put(E/'basis-reference-controller3271.py',old_controller.encode());put(E/'reference-controller.py',controller.encode())
save(E/'source-plan.json',spec);save(E/'request.json',request)
save(E/'whole-derivation.json',dict(schema='heptatorch.training-joint3368.strided56.H-whole-source-and-reference-request.v1',original_request=pin(Path('/tmp/HeptaTorch-joint3368-original-strided-source-request.json').read_bytes()),original_bootstrap=pin(original.encode()),successor_bootstrap=pin(generated.encode()),bootstrap_edits=edits,whole_bootstrap_forward_and_inverse=True,original_reference_controller=pin(old_controller.encode()),successor_reference_controller=pin(controller.encode()),reference_controller_edits=controller_edits,whole_reference_controller_forward_and_inverse=True,original_source_files=278,successor_source_files=312,old_source_subset_complete_unchanged=True,reference_root=old_spec['repository'],all_original_resources_and_process_requirements_unchanged=True,Torch_executed=False,native_executed=False))
put(E/'preparer-v1.py',Path('/tmp/HeptaTorch-joint3368-prepare-strided56-H-source.py').read_bytes());put(E/'preparer-v2.py',Path(__file__).read_bytes());put(E/'preparer-v1-failure.json',Path('/tmp/HeptaTorch-joint3368-56-H-source-preparer-first-failure.json').read_bytes())
files=[]
for p in sorted(E.iterdir()):
 assert p.is_file();b=p.read_bytes();files.append(dict(path=str(p.relative_to(R)),**pin(b),git_blob_sha=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest(),content=b.decode()))
m=dict(schema='heptatorch.training-joint3368.strided56.H-source-request-publication.v1',scope='Prepared, not executed. Complete original source bootstrap and physical-reference controller inverse. All old inputs and resources unchanged.',files=[{k:v for k,v in x.items() if k!='content'} for x in files]);save(E/'publication-manifest.json',m);b=(E/'publication-manifest.json').read_bytes();files.append(dict(path=NS+'/evidence/H-source-request-v1/publication-manifest.json',**pin(b),git_blob_sha=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest(),content=b.decode()))
print(json.dumps(dict(files=files,request=request)))
