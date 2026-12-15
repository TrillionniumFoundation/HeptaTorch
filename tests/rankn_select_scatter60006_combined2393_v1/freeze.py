from pathlib import Path
import ast,hashlib,importlib.util,json,os,stat
R=Path('/tmp/heptatorch_combined_scatter2393_v1')
F=R/'select356-v1';G=F/'qualification'
P=Path('/tmp/heptatorch_select_scatter60006_sixdtype_v2/finite-v1/qualification')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def sig(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,want=None):
 a=p.lstat();assert p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();assert sig(p.lstat())==sig(a) and len(b)==a.st_size
 if want:assert all(pin(b)[k]==v for k,v in want.items())
 return b
def save(p,o):
 b=(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
 return pin(b)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
parent_lock=json.loads(read(P/'source-lock.json'))
for n in ('cases.py','plan.json','native_core.py','qualify.py','replay.py'):assert read(G/n)==read(P/n,parent_lock['qualification'][n])
inv=json.loads(read(F/'review/whole-bindings-inverse.json'))
for n,x in inv['modules'].items():
 assert read(P/n).decode()==x['before'] and read(G/n).decode()==x['after']
 a=x['before']
 for e in x['edits']:assert a.count(e['before'])==e['count'];a=a.replace(e['before'],e['after'])
 assert a==x['after']
 for e in reversed(x['edits']):assert a.count(e['after'])==e['count'];a=a.replace(e['after'],e['before'])
 assert a==x['before']
for n,w in parent_lock['repository'].items():read(R/'repository'/n,w)
for n in ('cases.py','native_core.py','binding.py','support.py','qualify.py','replay.py'):ast.parse(read(G/n),filename=str(G/n))
report=json.loads(read(R/'own-cold-v1/report.json',dict(bytes=58516,sha256='d09a685c71fb6ce2c5e7a1e240a805476f8e51322c844f4a90930bbdbd641382')))
paths={str(Path(p).relative_to(R)) for p in report['inputs']};assert len(paths)==90
paths.update(('own-cold-v1/native/build.json','own-cold-v1/native/manifest.json','own-cold-v1/report.json'));assert len(paths)==93
local=('cases.py','native_core.py','binding.py','support.py','qualify.py','replay.py','plan.json')
lock=dict(schema=parent_lock['schema'],qualification={n:pin(read(G/n)) for n in local},repository=parent_lock['repository'],source_package={n:pin(read(R/n)) for n in sorted(paths)})
lp=save(G/'source-lock.json',lock)
s=module(G/'support.py','combined2393_select356_frozen_support')
inputs,_=s.sources(R/'repository',R,lp['sha256'])
binder,bound=s.admit(R/'repository',R,R/'own-cold-v1/native/build.json',R/'own-cold-v1/native/heptatorch')
assert bound==report['actual_artifact_binding'] and len(bound['artifacts'])==135 and bound['units']==43
assert bound['native_sha256']=='ca8949051685b9291c1ce5616ceaa5f890afb7c4ebfea286721dd41eaf3a19cb'
assert bound['source_sha256']=='08133c683273462ef095fa0bbdb82dbd076fa7a50527ba4eb4a9b2dae41dd892'
m=module(G/'cases.py','combined2393_select356_exact_plan');plan=m.plan()
assert json.loads(read(G/'plan.json'))==plan and len(plan['cases'])==130 and len(plan['controls'])==48
totals={k:0 for k in m.counts(plan['cases'][0])}
for control,rows in ((False,plan['cases']),(True,plan['controls'])):
 for row in rows:
  for k,v in m.counts(row,control).items():totals[k]+=2*v
inputs.recheck()
result=dict(status='PASS_SOURCE_ONLY_COMBINED2393_SELECT356_FULL135_ADMISSION',source_lock=lp,accepted_recipes=130,separate_controls=48,lifecycles=356,planned_counts=totals,qualification_sources=7,repository_sources=21,source_package_files=93,unique_physical_inputs=len(inputs.rows),five_original_modules_and_plan_byte_identical=True,all_whole_inverses=True,all135_actual_combined_cold_artifacts_bound=True,shared_repository_files_unchanged=True,native_executed=False,Torch_executed=False,qualification_transferred=False,official_comparison=None)
rp=save(F/'review/static-result.json',result)
print(json.dumps(dict(result=rp,**result),sort_keys=True))
