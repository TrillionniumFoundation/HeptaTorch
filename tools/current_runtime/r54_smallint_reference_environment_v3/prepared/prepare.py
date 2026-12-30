"""Exact v2 to v3 explicit-prefix data/argv repair; no H execution."""
import ast,copy,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def rec(b):return dict(pin(b),whole_utf8=b.decode())
def put(name,b):
 p=R/name
 with p.open('xb') as f:f.write(b)
 assert p.read_bytes()==b
 return dict(name=name,**pin(b))
original=(R/'ORIGINAL_PREFIX_CONTROLLER.py').read_bytes()
prior=(R/'PREVIOUS_CONTROLLER.py').read_bytes()
prior_inverse=json.loads((R/'PREVIOUS_CONTROLLER_INVERSE.json').read_bytes())
assert pin(prior)==dict(bytes=39496,sha256='2faf5097b9fd5c86da04a5b0e09ecbf90496ad708318833aae49bf90802cefa5')
assert prior_inverse['original']['whole_utf8'].encode()==original and prior_inverse['after']['whole_utf8'].encode()==prior
old_fixed_raw=(R/'PREVIOUS_FIXED.json').read_bytes();old_fixed=json.loads(old_fixed_raw)
fixed_raw=(R/'FIXED.json').read_bytes();fixed=json.loads(fixed_raw)
assert fixed['output']==old_fixed['output'][:-1]+'3' and old_fixed['output'].endswith('-v2')
assert {k:v for k,v in fixed.items() if k!='output'}=={k:v for k,v in old_fixed.items() if k!='output'}
current=prior.decode();steps=[]
def edit(old,new,purpose):
 global current
 assert current.count(old)==1
 before=current;i=current.index(old);current=current[:i]+new+current[i+len(old):]
 assert current[:i]+old+current[i+len(new):]==before
 steps.append(dict(purpose=purpose,offset=i,old=old,new=new,before=pin(before.encode()),after=pin(current.encode())))
edit('FIXED=json.loads('+repr(old_fixed_raw.decode())+')\n','FIXED=json.loads('+repr(fixed_raw.decode())+')\n',
     'Fresh independent v3 output; retain every original source, wheel, gate and resource.')
old='"--progress-bar","off","--report",str(pip_report)]'
new='"--progress-bar","off","--prefix",str(prefix),"--report",str(pip_report)]'
edit(old,new,'Select the explicitly copied isolated prefix as the pip installation destination; preserve the managed marker and all original runtime bytes.')
controller=current.encode();ast.parse(controller);compile(controller,'FRESH_REFERENCE_ENVIRONMENT.py','exec')
def functions(b):
 s=b.decode();return{n.name:ast.get_source_segment(s,n).encode() for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
assert functions(prior)==functions(controller)
assert '--break-system-packages' not in current
assert current.count('"--prefix",str(prefix)')==1
assert 'stdin=input_null' in current and 'open("/dev/null","rb")' in current
failure=(R/'V2_FAILURE.json').read_bytes();process=(R/'V2_PIP_PROCESS.json').read_bytes();stderr=(R/'V2_PIP_STDERR.txt').read_bytes()
assert pin(failure)==dict(bytes=4529,sha256='48f0d48766a0230135cd3af2ed2abfe885b1a60c4060d32a758b360f662f7534')
assert pin(process)==dict(bytes=4269,sha256='aa89eaa721f66958365d90e0e45f19d2481cb37ab38fe84e2b3790aef02c6b8f')
assert pin(stderr)==dict(bytes=434,sha256='150494b1aaa548d6114d1b441808bc74f098bd29b58104eba8404ff622229031')
assert json.loads(process)['exit_code']==1 and b'externally-managed-environment' in stderr
incremental=dict(schema='r54.smallint-classify.reference-environment.explicit-prefix-repair.v3',
 before=rec(prior),after=rec(controller),steps=steps,all_functions_byte_identical=True,
 broad_audit_byte_identical=True,all_wheels_and_resources_identical=True,
 fixed_data_changes=[dict(path='/output',before=old_fixed['output'],after=fixed['output'])],
 targeted_destination='out/prefix',marker_deleted=False,source_guard_disabled=False)
cumulative=copy.deepcopy(prior_inverse);cumulative['after']=rec(controller);cumulative['steps']+=steps
cumulative['schema']='r54.smallint-classify.fresh-reference-environment.whole-inverse.v3'
cumulative['actual_second_failure']={'job_id':'1a2c639d8b3-49c7-1fdc6','failure_git_blob':'911e3887459c4bb92ed6441552934b0b371e345f',
 'pip_process_git_blob':'8ba78d011dbc8ea58b557b5dc9de6dd7afb47a52','stderr_git_blob':'0775981b30a9a04c23db23dc8b2452ae7082eed5',
 'actual_pip_child':True,'exit_code':1,'new_output_required':True,'reason':'The original managed marker remains present; pip requires an explicit installation destination.'}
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
launch['idempotency_key']='r54-smallint-classify-fresh-reference-environment-v3'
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
 put('COMPLETE_CONTROLLER_INVERSE.json',enc(cumulative)),put('INCREMENTAL_PREFIX_REPAIR.json',enc(incremental)),
 put('REQUEST_RELATION.json',enc(dict(before=rec(old_q_raw),after=rec(q_raw),changes=changes(old_q,q)))),
 put('LAUNCH_RELATION.json',enc(dict(before=rec(old_l_raw),after=rec(enc(launch)),changes=changes(old_l,launch))))]
report=dict(status='PASS_LOCAL_V3_WHOLE_SOURCE_AND_FRESH_LAUNCH_BINDING_ONLY',controller=pin(controller),
 original=pin(original),previous=pin(prior),cumulative_inverse_steps=len(cumulative['steps']),incremental_steps=len(steps),
 all_functions_byte_identical=True,broad_audit_byte_identical=True,request=pin(q_raw),launch=pin(enc(launch)),
 resources=fixed['limits'],files=rows,H_executed=False,previous_actual_failures_preserved=True,
 marker_deleted=False,source_guard_disabled=False,explicit_target_prefix=str(Path(fixed['output'])/'prefix'),
 actual_reference_qualification=None,native_qualification=None)
put('PREPARED_REPORT.json',enc(report))
print(json.dumps({k:report[k] for k in ('status','controller','request','launch','cumulative_inverse_steps','incremental_steps')},sort_keys=True))
