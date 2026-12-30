"""Minimal stdin repair and fresh identities; all installation gates remain."""
import ast,copy,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def rec(b):return dict(pin(b),whole_utf8=b.decode())
def put(name,b):
 p=R/name;p.write_bytes(b);assert p.read_bytes()==b;return dict(name=name,**pin(b))
original=(R/'ORIGINAL_PREFIX_CONTROLLER.py').read_bytes()
prior=(R/'PREVIOUS_CONTROLLER.py').read_bytes()
prior_inverse=json.loads((R/'PREVIOUS_CONTROLLER_INVERSE.json').read_bytes())
assert pin(prior)==dict(bytes=39467,sha256='36cf97af933eee504a21430ddd75565b82cfac834226cbad81b4866ca83a7c2e')
assert prior_inverse['original']['whole_utf8'].encode()==original and prior_inverse['after']['whole_utf8'].encode()==prior
fixed_raw=(R/'FIXED.json').read_bytes();fixed=json.loads(fixed_raw)
old_fixed_raw=(R/'PREVIOUS_FIXED.json').read_bytes();old_fixed=json.loads(old_fixed_raw)
assert {k:v for k,v in fixed.items() if k!='output'}=={k:v for k,v in old_fixed.items() if k!='output'}
assert fixed['output']==old_fixed['output'][:-1]+'2' and old_fixed['output'].endswith('-v1')
current=prior.decode();steps=[]
def edit(old,new,purpose):
 global current
 assert current.count(old)==1
 i=current.index(old);before=current
 current=current[:i]+new+current[i+len(old):]
 assert current[:i]+old+current[i+len(new):]==before
 steps.append(dict(purpose=purpose,offset=i,old=old,new=new,before=pin(before.encode()),after=pin(current.encode())))
edit('FIXED=json.loads('+repr(old_fixed_raw.decode())+')\n','FIXED=json.loads('+repr(fixed_raw.decode())+')\n',
     'Fresh independent v2 output only; every original fixed input, wheel and resource remains unchanged.')
repair=json.loads((R/'STDIN_REPAIR.json').read_bytes())
edit(repair['old'],repair['new'],'Use a context-managed read-only /dev/null handle for child stdin, preserving the original broad mutation audit.')
controller=current.encode();ast.parse(controller);compile(controller,'FRESH_REFERENCE_ENVIRONMENT.py','exec')
assert current.endswith((R/'ENVIRONMENT_BODY.py').read_text())
def functions(b):
 s=b.decode();return{n.name:ast.get_source_segment(s,n).encode() for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
old_f,new_f=functions(prior),functions(controller)
assert old_f.keys()==new_f.keys()
changed=[name for name in old_f if old_f[name]!=new_f[name]]
assert changed==['declared_process']
for name in ('audit','mutation_target','verify_declared_wheels','verify_fresh_pip_report','verify_installed_records','verify_torch_members','download_wheel','walk_tree','copy_prefix','exact_stream'):
 assert old_f[name]==new_f[name]
incremental=dict(schema='r54.smallint-classify.reference-environment.stdin-repair.v2',
 before=rec(prior),after=rec(controller),steps=steps,changed_function_only=changed,
 broad_audit_byte_identical=True,all_wheels_and_resources_identical=True,
 fixed_data_changes=[dict(path='/output',before=old_fixed['output'],after=fixed['output'])])
cumulative=copy.deepcopy(prior_inverse);cumulative['after']=rec(controller);cumulative['steps']+=steps
cumulative['schema']='r54.smallint-classify.fresh-reference-environment.whole-inverse.v2'
cumulative['new_independent_preparation_limits']=fixed['limits']
cumulative['actual_prior_failure']={'job_id':'1a2c630761f-49c7-1fbc5','failure_git_blob':'26c0f8154bc4d3dbd702df42f2cb6d0c4f63f89e','actual_children':[],
 'new_output_required':True,'reason':'DEVNULL opens /dev/null O_RDWR before subprocess.Popen; the existing audit rejects it.'}
current=cumulative['original']['whole_utf8']
for s in cumulative['steps']:
 assert pin(current.encode())==s['before'];i=s['offset'];assert current[i:i+len(s['old'])]==s['old']
 current=current[:i]+s['new']+current[i+len(s['old']):];assert pin(current.encode())==s['after']
assert current.encode()==controller
for s in reversed(cumulative['steps']):
 i=s['offset'];assert current[i:i+len(s['new'])]==s['new'];current=current[:i]+s['old']+current[i+len(s['new']):]
assert current.encode()==original
old_q_raw=(R/'PREVIOUS_REQUEST.json').read_bytes();old_q=json.loads(old_q_raw)
q=copy.deepcopy(old_q);q.update(fixed=fixed,controller=pin(controller),program=controller.decode());q_raw=enc(q)
old_l_raw=(R/'PREVIOUS_LAUNCH.json').read_bytes();old_l=json.loads(old_l_raw)
launch=copy.deepcopy(old_l);launch['args'][4]=controller.decode();launch['stdin']=q_raw.decode()
launch['idempotency_key']='r54-smallint-classify-fresh-reference-environment-v2'
assert {k:v for k,v in launch.items() if k not in ('args','stdin','idempotency_key')}=={k:v for k,v in old_l.items() if k not in ('args','stdin','idempotency_key')}
assert launch['args'][:4]==old_l['args'][:4] and len(q_raw)<=262144 and len(controller)<131072
def changes(a,b,p=''):
 if type(a) is not type(b):return[dict(path=p,before=a,after=b)]
 if isinstance(a,dict):
  assert a.keys()==b.keys();return[y for k in sorted(a) for y in changes(a[k],b[k],p+'/'+k)]
 if isinstance(a,list):
  assert len(a)==len(b);return[y for i in range(len(a)) for y in changes(a[i],b[i],p+'/'+str(i))]
 return[] if a==b else[dict(path=p,before=a,after=b)]
rows=[put('FRESH_REFERENCE_ENVIRONMENT.py',controller),put('REQUEST.json',q_raw),put('LAUNCH.json',enc(launch)),
 put('COMPLETE_CONTROLLER_INVERSE.json',enc(cumulative)),put('INCREMENTAL_STDIN_REPAIR.json',enc(incremental)),
 put('REQUEST_RELATION.json',enc(dict(before=rec(old_q_raw),after=rec(q_raw),changes=changes(old_q,q)))),
 put('LAUNCH_RELATION.json',enc(dict(before=rec(old_l_raw),after=rec(enc(launch)),changes=changes(old_l,launch))))]
report=dict(status='PASS_LOCAL_V2_WHOLE_SOURCE_AND_FRESH_LAUNCH_BINDING_ONLY',controller=pin(controller),
 original=pin(original),previous=pin(prior),cumulative_inverse_steps=5,incremental_steps=2,
 all_helpers_except_declared_process_byte_identical=True,broad_audit_byte_identical=True,
 request=pin(q_raw),launch=pin(enc(launch)),resources=fixed['limits'],files=rows,H_executed=False,
 previous_actual_failure_preserved=True,actual_reference_qualification=None,native_qualification=None)
put('PREPARED_REPORT.json',enc(report))
print(json.dumps({k:report[k] for k in ('status','controller','request','launch','cumulative_inverse_steps','incremental_steps')},sort_keys=True))
