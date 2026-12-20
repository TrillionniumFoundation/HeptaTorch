"""Verify complete source extraction and run the explicit caller equations."""
import argparse,hashlib,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'basis'));sys.path.insert(0,str(HERE))
import release_callers as C
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();assert ident(s)==ident(p.lstat());return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def snap(paths):return[dict(path=str(p),physical=ident(p.stat()),**pin(read(p)))for p in paths]
def parse(raw):
 rows={};name=None;parts=[]
 for line in raw.splitlines(keepends=True):
  if line.startswith(b'fn '):
   assert name is None;name=line[3:line.index(b'(')].decode();assert name not in rows;parts=[line]
   if line.rstrip().endswith(b'external()'):rows[name]=line;name=None
  elif name is not None:
   parts.append(line)
   if line==b'end\n':rows[name]=b''.join(parts);name=None
 assert name is None;return rows
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.fork','os.posix_spawn'))or event=='os.system':raise RuntimeError('source proof cannot execute native processes')
 if event=='import'and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('no Torch')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a=argparse.ArgumentParser();a.add_argument('--inputs',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();root=args.inputs.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit)
 paths=sorted(list((root/'inputs').rglob('*.hepta'))+[root/'source-capture.json']+list(HERE.glob('*.py'))+list((HERE/'basis').glob('*.py')));before=snap(paths);put(out/'inputs-before.json',enc(before))
 for p in list(HERE.glob('*.py'))+list((HERE/'basis').glob('*.py')):put(out/'executed-source'/p.relative_to(HERE),read(p))
 try:
  capture=json.loads(read(root/'source-capture.json'));m={}
  for label,sha in [('current','0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'),('previous','8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')]:
   raw=read(root/'inputs'/('runtime-'+label+'.hepta'));assert pin(raw)['sha256']==sha;whole=parse(raw);owners=read(root/'inputs'/('owners-'+label+'.hepta'));assert pin(owners)==dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806');unit=parse(owners);whole['make_trial']=unit['make_trial'];m[label]={}
   rows=[r for r in capture['functions']if r['identity']==label]
   for r in rows:
    b=read(root/r['path']);assert pin(b)=={k:r[k]for k in('bytes','sha256')}and whole[r['name']]==b;m[label][r['name']]=b
   assert len(rows)==len(m[label])==29
  proof=C.prove(m['current'],m['previous']);put(out/'proof.json',enc(proof));after=snap(paths);put(out/'inputs-after.json',enc(after));assert before==after
  report=dict(status=proof['status'],proof=pin(enc(proof)),inputs_unchanged=True,whole_inverse_functions=29,storage_paths=len(proof['so_storage_release']['source']['paths']),trim_paths=len(proof['dview_trim_preserve']['source']['paths']),migration_segments=len(proof['so_state_migrate']['segments']),source33_admitted=False)
  put(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
 except BaseException as e:
  put(out/'failure.json',enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
