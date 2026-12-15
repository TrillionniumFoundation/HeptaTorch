from pathlib import Path
import ast,difflib,hashlib,importlib.util,json,os,stat
R=Path('/tmp/heptatorch_select_scatter60006_sixdtype_v2')
P=Path('/tmp/heptatorch_scope_public_gap2379_v1')
G=R/'finite-v1/qualification';V=R/'finite-v1/review';V.mkdir(exist_ok=True)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def sig(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,expected=None):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 b=p.read_bytes();assert sig(p.lstat())==sig(s) and len(b)==s.st_size
 if expected:assert all(pin(b)[k]==v for k,v in expected.items())
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def save(p,x):b=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();put(p,b);return pin(b)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
parent_lock=json.loads(read(P/'finite-v1/qualification/source-lock.json'))
for name,e in parent_lock['repository'].items():
 source=P/'repository'/name;before=source.lstat();b=read(source,e);dst=R/'repository'/name
 if not dst.exists():put(dst,b)
 assert read(dst)==b and sig(source.lstat())==sig(before)
put(R/'finite-v1/original-process.py',read(P/'finite-v1/original-process.py'))
save(V/'parent-lock.json',parent_lock)
before=read(P/'finite-v1/qualification/cases.py').decode();after=read(G/'cases.py').decode()
edits=[]
for op,a,b,c,d in difflib.SequenceMatcher(a=before,b=after,autojunk=False).get_opcodes():
 if op!='equal':edits.append(dict(before_start=a,before_end=b,after_start=c,after_end=d,before=before[a:b],after=after[c:d]))
forward=before
for e in reversed(edits):
 assert forward[e['before_start']:e['before_end']]==e['before']
 forward=forward[:e['before_start']]+e['after']+forward[e['before_end']:]
assert forward==after
reverse=after
for e in reversed(edits):
 assert reverse[e['after_start']:e['after_end']]==e['after']
 reverse=reverse[:e['after_start']]+e['before']+reverse[e['after_end']:]
assert reverse==before
def functions(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
bf,af=functions(before),functions(after)
changed={'data','expected_output','cases','controls','plan'}
assert all(bf[n]==af[n] for n in bf if n not in changed)
assert bf['cases'].replace('def cases():','def f32_cases():',1)==af['f32_cases']
assert bf['controls'].replace('def controls():','def f32_controls():',1)==af['f32_controls']
case_inverse=dict(schema='heptatorch.select-scatter60006.sixdtype-cases-full-inverse.v2',before=before,after=after,
 before_pin=pin(before),after_pin=pin(after),edits=edits,whole_forward_and_inverse=True,
 unchanged_original_functions=[n for n in bf if n not in changed],original_geometry_and_control_functions_preserved_under_names=['f32_cases','f32_controls'])
save(V/'cases-whole-inverse.json',case_inverse)
core_before=read(P/'finite-v1/qualification/native_core.py');assert read(G/'native_core.py')==core_before
m=module(G/'cases.py','sixdtype_frozen_public_plan')
plan=m.plan();assert read(G/'plan.json')==(json.dumps(plan,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
oldplan=json.loads(read(P/'finite-v1/qualification/plan.json'))
assert plan['cases'][:20]==oldplan['cases']
assert plan['controls'][:8]==[x for x in oldplan['controls'] if x['id']!='bool-current-domain']
assert len(plan['cases'])==130 and len(plan['controls'])==48
totals={k:0 for k in m.counts(plan['cases'][0])}
for control,rows in [(False,plan['cases']),(True,plan['controls'])]:
 for row in rows:
  for k,v in m.counts(row,control).items():totals[k]+=2*v
for name in ['binding.py','support.py','qualify.py','replay.py','native_core.py','cases.py']:
 compile(read(G/name),str(G/name),'exec',dont_inherit=True,optimize=0)
inv=json.loads(read(V/'module-whole-inverse.json'))
for name,row in inv['modules'].items():
 assert read(G/name)==row['after'].encode()
 back=row['after']
 for e in reversed(row['edits']):
  assert back.count(e['after'])==e['count'];back=back.replace(e['after'],e['before'])
 assert back==row['before']
report=json.loads(read(R/'own-cold-v1/report.json'))
package_paths={str(Path(p).relative_to(R)) for p in report['inputs']}
assert len(package_paths)==78
package_paths.update(['own-cold-v1/native/build.json','own-cold-v1/native/manifest.json','own-cold-v1/report.json','README.md'])
assert len(package_paths)==82
local=['cases.py','native_core.py','binding.py','support.py','qualify.py','replay.py','plan.json']
lock=dict(schema='heptatorch.select-scatter60006.sixdtype-qualification-sources.v2',
 qualification={n:pin(read(G/n)) for n in local},
 repository=parent_lock['repository'],
 source_package={n:pin(read(R/n)) for n in sorted(package_paths)})
lp=save(G/'source-lock.json',lock)
s=module(G/'support.py','sixdtype_whole_support')
inputs,_=s.sources(R/'repository',R,lp['sha256']);binder,bound=s.admit(R/'repository',R,R/'own-cold-v1/native/build.json',R/'own-cold-v1/native/heptatorch')
assert len(bound['artifacts'])==135 and bound['native_sha256']=='75cfdf30f245e32f7883f95d1b59597b16bf1345e4f3f81b319c60f75943f492'
inputs.recheck()
result=dict(status='PASS_SOURCE_ONLY_FULL135_ADMISSION_AND_PLAN',source_lock=lp,
 expected_lifecycles=356,accepted_recipes=130,separate_controls=48,planned_counts=totals,
 qualification_sources=7,unchanged_repository_sources=21,source_package_files=82,unique_physical_inputs=len(inputs.rows),
 native_core_byte_identical=True,original_f32_successes_and_remaining_controls_exact=True,
 all_module_inverses=True,actual_cold_bound_without_product_execution=True,
 native_executed=False,Torch_executed=False,official_semantics=None)
rp=save(V/'static-result.json',result)
print(json.dumps(dict(result=rp,**result),sort_keys=True))
