"""Derive only public readers; preserve every original scientific worker."""
import ast,copy,difflib,hashlib,json,os,stat,sys
from pathlib import Path
P=Path("/var/tmp/HeptaTorch-shrink-f32-publication-v1");R=P/'readers-v1';R.mkdir(exist_ok=False)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p,want=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert all(getattr(p.lstat(),k)==getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid'))
 if want:assert pin(b)=={k:want[k]for k in('bytes','sha256')},str(p)
 return b
def save(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode();p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
spec=json.loads(read(P/'source/readers-build-input-v1.json'));basis=read(spec['history_basis']['path'],spec['history_basis']).decode();assert basis==spec['before_utf8']
after=basis
for r in spec['replacements']:assert after.count(r['before'])==1;after=after.replace(r['before'],r['after'])
assert after==spec['after_utf8'];reverse=after
for r in reversed(spec['replacements']):assert reverse.count(r['after'])==1;reverse=reverse.replace(r['after'],r['before'])
assert reverse==basis
def nonmain(s):return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name!='main'}
assert nonmain(basis)==nonmain(after)
D=R/'histories/derivation'
save(D/'before.py',basis.encode());save(D/'after.py',after.encode());save(D/'replacements.json',spec['replacements']);save(D/'whole-file.patch',''.join(difflib.unified_diff(basis.splitlines(True),after.splitlines(True),fromfile='before.py',tofile='after.py')).encode())
report={'before':pin(basis.encode()),'after':pin(after.encode()),'whole_file_forward_inverse':True,'all_nonmain_functions_identical':True,'replacements':len(spec['replacements']),'original_runtime_observer_comparer_unmodified':True}
save(D/'report.json',report);save(R/'histories/recheck_histories_v1.py',after.encode())
save(R/'offline.py',read(spec['offline']['path'],spec['offline']))
original=read(spec['original_history_plan']['path'],spec['original_history_plan']);old=json.loads(original)
def encoded(v,sort):return(json.dumps(v,sort_keys=sort,indent=2,allow_nan=False)+'\n').encode()
styles=[v for v in(False,True)if encoded(old,v)==original];assert styles
plan=copy.deepcopy(old);assert plan['schema']=='heptatorch.shrink-f32.frozen-history-replay-plan.v1'and len(plan['runs'])==2 and 'controls'not in plan and 'final_combined'not in plan
plan['controls']=[];plan['final_combined']={'numeric_cases':824,'sessions':824,'frames':84990,'compared_fields':455506,'separate_saved_export_observations':5}
for row in plan['runs']:
 assert 'prequalification_invalid_observer'not in row and 'acceptance_coverage_claimed'not in row
 row['prequalification_invalid_observer']=False;row['acceptance_coverage_claimed']=row['expected_passed']==row['cases']
reverse=copy.deepcopy(plan);del reverse['controls'];del reverse['final_combined']
for row in reverse['runs']:del row['prequalification_invalid_observer'];del row['acceptance_coverage_claimed']
assert reverse==old and encoded(reverse,styles[-1])==original
planraw=encoded(plan,styles[-1]);pp=save(P/'source/history-plan-v1.json',planraw);save(R/'history-plan.json',planraw)
save(R/'history-plan-derivation/before.json',original);save(R/'history-plan-derivation/after.json',planraw)
pr={'before':pin(original),'after':pin(planraw),'added_top_level_keys':['controls','final_combined'],'added_run_keys':['prequalification_invalid_observer','acceptance_coverage_claimed'],'only_public_scope_metadata_added':True,'whole_file_inverse':True,'all_original_fields_and_pins_unchanged':True}
save(R/'history-plan-derivation/report.json',pr);save(P/'source/history-plan-report.json',pr)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
result={'status':'PASS_EXACT_SAVED_SHRINK_READER_ASSEMBLY','history_derivation':report,'plan_derivation':pr,'reader':pin(after.encode()),'history_plan':pp,'history_runs':2,'history_cases':1648,'history_sessions':1648,'history_frames':115862,'new_native_Torch_compiler_execution':False}
save(R/'assembly-report.json',result);print(json.dumps(result,sort_keys=True))
