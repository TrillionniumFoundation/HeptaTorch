"""Materialize strictly reversible saved-record readers for standalone N and joint J."""
import ast,difflib,hashlib,json,os,sys,time
from pathlib import Path
F=Path('/var/tmp/HeptaTorch-weighted-f64-joint-publication-v1')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
started=time.monotonic();inp=json.loads((F/'source/readers-build-input-v1.json').read_bytes());R=F/'readers-v1';R.mkdir(exist_ok=False)
Q=Path(inp['l1_packet']);reports={}
def derive(root,obj,name):
 before=obj['before'].encode();after=obj['after'].encode();reps=obj['replacements'];text=before.decode()
 ast.parse(before);ast.parse(after)
 for pair in reps:assert text.count(pair['before'])==1;text=text.replace(pair['before'],pair['after'],1)
 assert text.encode()==after
 for pair in reversed(reps):assert text.count(pair['after'])==1;text=text.replace(pair['after'],pair['before'],1)
 assert text.encode()==before
 old=ast.parse(before);new=ast.parse(after)
 def unchanged(t):return {n.name:ast.get_source_segment(t[0],n)for n in t[1].body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name!='main'}
 assert unchanged((before.decode(),old))==unchanged((after.decode(),new))
 save(root/name,after);save(root/'derivation/before.py',before);save(root/'derivation/after.py',after);save(root/'derivation/replacements.json',reps)
 save(root/'derivation/whole-file.patch',''.join(difflib.unified_diff(before.decode().splitlines(keepends=True),after.decode().splitlines(keepends=True),fromfile='before.py',tofile='after.py')).encode())
 report={'before':pin(before),'after':pin(after),'replacement_count':len(reps),'whole_file_forward_inverse':True,'all_non_main_functions_byte_identical':True,'only_paths_metadata_and_fixed_population_bindings_changed':True,'new_native_Torch_compiler_execution':False}
 save(root/'derivation/report.json',report);return report
for name,obj in inp['variants'].items():
 assert Path(obj['before_path']).read_bytes()==obj['before'].encode()
 root=R/('regressions-'+name);reports[name]=derive(root,obj,'replay_current_regressions_v1.py')
 save(root/'offline.py',(Q/'offline.py').read_bytes())
 for p in sorted((Q/'source/targeted').rglob('*')):
  if p.is_file():save(root/'source/targeted'/p.relative_to(Q/'source/targeted'),p.read_bytes())
reports['histories']=derive(R/'histories',inp['history'],'recheck_histories_v1.py')
save(R/'history-plan.json',inp['plan']);save(R/'offline.py',(Q/'offline.py').read_bytes())
report={'status':'PASS_EXACT_REVERSIBLE_READERS','reports':reports,'history_runs':len(inp['plan']['runs']),'new_native_Torch_compiler_execution':False,'seconds':time.monotonic()-started}
save(R/'report.json',report);print(json.dumps(report,sort_keys=True))
