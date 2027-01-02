import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
start=time.monotonic();cpu=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
base=Path('/workspace/library-files/heptatorch-execution-cp175/precision/f32-lowp-explicit-seed-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
rows=[]
for role in('leaf','view'):
 d=base/('regressions4068-'+role+'-controls-v1');binder=d/('PREPARE_F64_'+role.upper()+'12_ON4068.v1.py')
 tree=ast.parse(binder.read_bytes());expected=next(ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='EXPECTED'for t in n.targets))
 for name,want in expected.items():
  b=(d/name).read_bytes();assert (len(b),hashlib.sha256(b).hexdigest())==want
  if name.endswith('.py'):ast.parse(b)
 j=json.loads((d/'COMPLETE_WORKER_INVERSE.json').read_bytes());old=j['worker']['before_body'];new=j['worker']['after_body'];inverse=new
 assert len(j['worker']['edits'])==4
 for e in reversed(j['worker']['edits']):
  assert inverse.count(e['after'])==1;inverse=inverse.replace(e['after'],e['before'])
 assert inverse==old
 def fn(s):return {f.name:ast.get_source_segment(s,f)for f in ast.parse(s).body if isinstance(f,ast.FunctionDef)}
 assert fn(old)==fn(new)
 q=json.loads((d/'ORIGINAL_REQUEST.json').read_bytes());ref=json.loads((d/'FIXED_REFERENCE12_REPORT.json').read_bytes());plan=json.loads((d/('PLAN_'+('LEAF'if role=='leaf'else'NONLEAF')+'_SEED12.v1.json')).read_bytes())
 assert len(plan['cases'])==len(ref['cases'])==ref['completed_cases']==ref['passed_cases']==12 and ref['completed_stages']==48
 for s,w in zip(plan['cases'],ref['cases']):assert enc(s)==enc(w['spec'])and len(w['stages'])==4
 rows.append(dict(role=role,whole_worker_inverse=True,complete_original_function_bodies_equal=sorted(fn(old)),four_source_identity_edits_only=True,binder=pin(binder.read_bytes()),files={n:pin((d/n).read_bytes())for n in expected},original_client=q['client_manifest'],limits=q['limits']))
r=dict(status='PASS_TWO_COMPLETE_IDENTITY_ONLY_F64_SEED12_CONTROL_RELATIONS',cohorts=rows,native_executed=False,Torch_executed=False,actual_new_image_binding_checked=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
assert r['CPU_seconds']<=10 and r['wall_seconds']<=15
b=enc(r);p=base/'REGRESSIONS4068_STATIC_PREPARATION.json'
with p.open('xb')as f:assert f.write(b)==len(b)
assert p.read_bytes()==b;print(b.decode(),end='')
