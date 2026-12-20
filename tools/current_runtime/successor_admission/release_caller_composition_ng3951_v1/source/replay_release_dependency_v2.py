"""Fresh whole-byte replay of the independently published release dependency."""
import argparse,hashlib,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE/'dependency'))
import release_source as R
import release_integer_bounds as I
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();assert ident(p.lstat())==ident(s);return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def snap(paths):return[dict(path=str(p),physical=ident(p.stat()),**pin(read(p)))for p in paths]
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.fork','os.posix_spawn'))or event=='os.system':raise RuntimeError('source dependency replay cannot launch native processes')
 if event=='import'and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('no Torch')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a=argparse.ArgumentParser();a.add_argument('--inputs',type=Path,required=True);a.add_argument('--output',type=Path,required=True);v=a.parse_args();root=v.inputs.resolve();out=v.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit)
 paths=sorted([p for p in(root/'inputs').rglob('*')if p.is_file()]+[root/'input-capture.json',Path(__file__).resolve()]+list((HERE/'dependency').glob('*.py')));before=snap(paths);put(out/'inputs-before.json',enc(before))
 for p in [Path(__file__).resolve()]+list((HERE/'dependency').glob('*.py')):put(out/'executed-source'/p.relative_to(HERE),read(p))
 try:
  b={n:read(root/'inputs/current'/(n+'.hepta'))for n in('so_extent_release','so_extent_remove','so_uget','so_uput')};assert all(b[n]==read(root/'inputs/previous'/(n+'.hepta'))for n in b)
  source=enc(R.prove(b));integer=enc(I.prove());assert source==read(root/'inputs/release/source-proof.json');assert integer==read(root/'inputs/release/integer-bounds.json');put(out/'source-proof.json',source);put(out/'integer-bounds.json',integer)
  after=snap(paths);put(out/'inputs-after.json',enc(after));assert before==after;report=dict(status='PASS_INDEPENDENT_RELEASE_SOURCE_AND_INTEGER_REPLAY',source=pin(source),integer=pin(integer),all_inputs_unchanged=True,new_execution=True,source33_admitted=False);put(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
 except BaseException as e:put(out/'failure.json',enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
