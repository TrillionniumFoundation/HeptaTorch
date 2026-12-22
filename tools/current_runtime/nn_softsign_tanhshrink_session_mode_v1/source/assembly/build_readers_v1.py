"""Derive only public readers; preserve every original scientific worker."""
import ast,difflib,hashlib,json,os,stat
from pathlib import Path
P=Path("/var/tmp/HeptaTorch-activation-mode-joint-publication-v1");R=P/'readers-v1';R.mkdir(exist_ok=False)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p,want=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert p.lstat()==s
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
save(R/'history-plan.json',read(spec['history_plan']['path'],spec['history_plan']))
source=Path(spec['regression_root']);read(source/'replay_current_regressions_v1.py',spec['regression_entry']);copied=[]
for p in sorted(source.rglob('*')):
 if p.is_dir():continue
 rel=p.relative_to(source)
 if rel.parts[0]in('source','derivation')or str(rel)in('replay_current_regressions_v1.py','offline.py'):
  b=read(p);save(R/'regressions'/rel,b);copied.append({'source':str(p),'path':str(rel),**pin(b)})
save(R/'assembly-report.json',{'status':'PASS_EXACT_PUBLIC_READER_ASSEMBLY','history_derivation':report,'regression_files':copied,'original_regression_source_bytes_unchanged':True,'native_Torch_compiler_execution':False})
print(json.dumps({'status':'PASS','history':report,'regression_files':len(copied)},sort_keys=True))
