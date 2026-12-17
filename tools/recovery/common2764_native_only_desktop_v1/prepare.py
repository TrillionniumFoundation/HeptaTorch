from pathlib import Path
import ast,hashlib,json,shutil,stat,importlib.util,sys
D=Path('/tmp/HeptaTorch-F64SeedUnion2764-source-desktop-v1')
N=Path('/tmp/HeptaTorch-common2764-native-only-20261216-v1')
R=N/'HeptaTorch';E=N/'execution'
assert not N.exists()
raw=(D/'combined-source-preflight-v1/core/report.json').read_bytes()
assert len(raw)==193838 and hashlib.sha256(raw).hexdigest()=='3bb4004e71eb394104cfc0b5ad750b3656067e350b15bcd26351e3fb95b3fe7a'
rows=json.loads(raw)['source_inputs'];assert len(rows)==579
N.mkdir();R.mkdir()
copied={}
for relative,pin in sorted(rows.items()):
 src=D/'HeptaTorch'/relative;dst=R/relative
 assert not src.is_symlink() and src.resolve().is_relative_to(D/'HeptaTorch')
 s=src.stat();assert stat.S_ISREG(s.st_mode)
 data=src.read_bytes();assert dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())==pin
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 data2=dst.read_bytes();assert data2==data and stat.S_IMODE(dst.stat().st_mode)==stat.S_IMODE(s.st_mode)
 assert src.read_bytes()==data and src.stat().st_mtime_ns==s.st_mtime_ns
 copied[relative]=dict(**pin,mode=stat.S_IMODE(s.st_mode))
def load(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
p=R/'tools/ci/common2764_f64_boundaries_v1/run.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='7c6764e957f09d4dbf17c10d956fdbb77c0320c1df74ab76c52e6197354cabc0'
ci=load(p,'common2764_native_only_fixed_core')
lock,before=ci.fixed_inputs();assert before==rows
assert not ci.GENERATED.exists() and not ci.GENERATED_LAYOUT.exists() and not ci.GENERATED_JOINT.exists()
plan=ci.make_plan(E,lock,before);assert len(plan['stages'])==23
selected_indices=[0,1,2,*range(5,18)]
selected=[plan['stages'][i]['name'] for i in selected_indices]
expected=['restore-parent2662','restore-inputs2671','restore-inputs2699','source-donor2553','cold-common2671','cold-common2678','cold-common2699','cold-common2711','observe-entire-cold2711','cold-common2712','cold-common2713','observe-entire-cold2713','cold-common2764','observe-entire-cold2764','check-entire2712-source','check-entire-boundary-source']
assert selected==expected and len(selected)==16
resource=ci.previous.resource_module(ci.previous.fixed_inputs()[0]);profile=ci.limits()
observation=resource.observation(N,E);assert resource.violation(observation,profile,startup=True) is None
receipt=dict(status='PASS_579_EXACT_SOURCE_BYTES_MODES_AND_ORIGINAL23_PLAN_NATIVE_ONLY_SELECTION',
 full_source_report=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
 copied_source_files=copied,copied_bytes=sum(p['bytes'] for p in rows.values()),source_inputs=before,
 full_plan=plan,selected_indices_1based=[i+1 for i in selected_indices],selected_stages=selected,
 excluded_stages=[s['name'] for i,s in enumerate(plan['stages']) if i not in selected_indices],
 original_resource_profile=profile,actual_preflight=observation,
 native_runtime_executed=False,Torch_executed=False,numerical_qualification_granted=False)
(N/'copy-and-plan.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
(N/'complete23-plan.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n')
(N/'source-copy-manifest.json').write_text(json.dumps(copied,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=receipt['status'],root=str(N),source_count=len(rows),copied_bytes=receipt['copied_bytes'],selected_stages=selected,excluded_stages=receipt['excluded_stages'],profile=profile,observation=observation)))
