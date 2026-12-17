#!/usr/bin/env python3
"""Run one newly scoped parent failure then the complete 2925 four-case gate."""
import gzip,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
BUILDROOT=Path('/dev/shm/heptatorch-generalrank2925-recovery-v2')
BASE=BUILDROOT/'restored2912/cold-root/cold/native/heptatorch'
BUILDER=BUILDROOT/'repo/tools/current_runtime/typed_leaf_general2912_v1/build.py'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 with Path(p).open('rb') as f:return dict(bytes=Path(p).stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[-1]})
save(R/'pair-affinity.json',dict(allowed=allowed,selected=sorted(os.sched_getaffinity(0))))
need(pin(BASE)==dict(bytes=11034624,sha256='9b4a37157ad9bbd072298dc2147d224e3a8dcc25701cfbaae9b257ccc713bdcd'),'exact saved parent ELF')
need(pin(BUILDER)['sha256']=='1284785c2286fb1bba857174de6e3e4e0902db8cda3e131c37de923e16b7344d','exact complete subprocess capture')
fixture=R/'fixture/general-rank4.py';reference=R/'reference-v1/actual/report.json'
need(pin(fixture)['sha256']=='9ab92daea9084ec81ed4c8cf22eb58a2cc9c634ffc7f7fedf6c3af03187a7b7a','frozen full observer')
need(pin(reference)==dict(bytes=119983,sha256='18e7fd9f0698a0929e5eb27ac4066b351d55eeb70d6d434617b50f72427ada5e'),'actual fresh exact reference')
source_paths=[Path(__file__),BUILDER,BASE,fixture,reference,R/'run-native.py',*[x for x in (R/'fixture/source').iterdir() if x.is_file()]]
before={str(p):pin(p) for p in source_paths};save(R/'pair-inputs-before.json',before)
spec=importlib.util.spec_from_file_location('general_rank_complete_capture',BUILDER);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
baseline_error=None
try:
 m.run([sys.executable,'-I','-S','-B',str(fixture),'--mode','native','--binary',str(BASE),'--reference',str(reference),'--output',str(R/'parent2912-v1')],R/'parent2912-process',900)
except BaseException:baseline_error=traceback.format_exc()
save(R/'parent2912-observed-failure.json',dict(expected_failure_observed=baseline_error is not None,original_child_exception=baseline_error,scope='new six-axis diagnostic on fully restored original ELF; previous numeric qualification is not transferred'))
t=json.loads((R/'parent2912-process/terminal.json').read_bytes());p=json.loads((R/'parent2912-v1/report.json').read_bytes())
need(baseline_error is not None and t['exit_code']==1 and not t['timed_out'] and t['stdout_EOF'] and t['stderr_EOF'],'complete actual parent failure terminal')
need(p['cases']==0 and p['planned_cases']==4 and len(p['failures'])==1 and p['failures'][0]['case']['route']=='identity' and p['failures'][0]['error']=='(7, [])','exact first unsupported six-axis parent case')
snapshots=json.loads((R/'parent2912-v1/owner-snapshots.json').read_bytes());owners={}
for row in snapshots:old=owners.setdefault(row['sha256'],row['bytes']);need(old==row['bytes'],'consistent complete Owner length')
need({x.name for x in (R/'parent2912-v1/owners').glob('*.bin.gz')}=={h+'.bin.gz' for h in owners},'all baseline Owner files')
for h,size in owners.items():
 digest=hashlib.sha256();n=0
 with gzip.open(R/'parent2912-v1/owners'/(h+'.bin.gz'),'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):digest.update(b);n+=len(b)
 need(n==size and digest.hexdigest()==h,'complete baseline Owner CRC SHA and EOF')
save(R/'parent2912-full-readback.json',dict(status='PASS_COMPLETE_CAPTURE_OF_NEW_PARENT2912_FAILURE',cases_completed=0,planned_cases=4,actual_native_failure=p['failures'][0],terminal=t,owner_observations=len(snapshots),unique_owner_files=len(owners),all_unique_owner_bytes=sum(owners.values()),all_original_Owner_read=True,parent_numeric_qualification_transferred=False))
candidate=m.run([sys.executable,'-I','-S','-B',str(R/'run-native.py'),'--build',str(BUILDROOT/'cold-v2'),'--fixture',str(fixture),'--reference',str(reference),'--binding',str(BUILDROOT/'repo/tests/typed_leaf_general2912_v1/binding.py'),'--output',str(R/'candidate2925-v1')],R/'candidate2925-process',1200)
q=json.loads((R/'candidate2925-v1/qualification.json').read_bytes());need(q['status']=='PASS_ACTUAL2925_GENERAL_RANK4_COMPLETE_NATIVE_PREDICATES' and q['cases']==4,'complete four-case candidate qualification')
need(before=={n:pin(n) for n in before},'all pair inputs unchanged');save(R/'pair-inputs-after.json',before)
save(R/'pair-qualification.json',dict(status='PASS_NEW_GENERAL_RANK4_PARENT_FAILURE_AND_ACTUAL2925_NATIVE',parent_failure=p['failures'][0],candidate=q,candidate_outer_terminal=candidate,same_fresh_reference=True,full_PyTorch_rewrite_complete=False))
print(json.dumps(dict(status='PASS_NEW_GENERAL_RANK4_PARENT_FAILURE_AND_ACTUAL2925_NATIVE',parent_cases_completed=0,new_cases=4,backward_calls=q['backward_calls'],frames=q['frames'],owner_observations=q['owner_observations'],unique_owner_files=q['unique_owner_files'])),flush=True)
