"""One fresh direct cold build, retaining full input identities and process streams."""
import argparse,hashlib,json,shutil,stat,subprocess,sys
from pathlib import Path
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def row(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();b=p.read_bytes()
 assert all(getattr(s,k)==getattr(p.lstat(),k) for k in ATTRS)
 return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'physical':{k:getattr(s,k) for k in ATTRS}}
def save(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2,sort_keys=True);f.write('\n')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ['materialized','output','logs']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();a.logs.mkdir(parents=True,exist_ok=False);assert not a.output.exists()
 W=Path(__file__).resolve().parent;M=a.materialized;S=M/'candidate/tools/current_runtime/source';C=M/'candidate/tools/current_runtime/build.py';I=M/'candidate/tools/stack_budget/inspect_stack.py';T=M/'toolchain'
 manifest=json.loads((S/'manifest.json').read_bytes())
 paths=[S/'runtime.hepta',S/'manifest.json']+[S/u['path'] for u in manifest['units']]+[C,I,T/'stack-module-compiler',T/'stack-linker-session',W/'control.py',Path(__file__).resolve()]
 assert len(paths)==39 and len(set(paths))==39
 before=[row(p) for p in paths];save(a.logs/'inputs-before.json',before)
 assert before[0]['sha256']=='0dadc4c4bd83f277139dbcb3b0f1a8d0442759bf149337df03efecadfc358ae2'
 assert before[1]['sha256']=='3561b8bdb28018c86194fc7d4c503030cca3bf24162118687f7125dd8d067ea5'
 a.output.parent.mkdir(parents=True,exist_ok=True)
 free=shutil.disk_usage(a.output.parent).free;assert free>=300000000,free
 save(a.logs/'space-preflight.json',{'free':free,'estimated_new_bytes':100000000,'minimum_remaining':200000000,'inputs':39,'core_producer_inputs':38,'launcher_additional_inputs':1,'original_14_limits_unchanged':True})
 argv=[sys.executable,'-I','-S','-B',str(W/'control.py'),'--output',str(a.logs/'builder-control'),'--cwd','/tmp','--timeout','180','--',sys.executable,'-I','-S','-B',str(C),'--manifest',str(S/'manifest.json'),'--source-root',str(S),'--compiler',str(T/'stack-module-compiler'),'--linker',str(T/'stack-linker-session'),'--output',str(a.output)]
 code=subprocess.call(argv,stdin=subprocess.DEVNULL)
 after=[row(p) for p in paths];save(a.logs/'inputs-after.json',after);assert before==after
 save(a.logs/'closure.json',{'child_exit':code,'input_count':39,'all_inputs_bytes_mode_and_physical_unchanged':True,'fresh_build_attempt':True,'native_executed':False})
 raise SystemExit(code)
if __name__=='__main__':main()
