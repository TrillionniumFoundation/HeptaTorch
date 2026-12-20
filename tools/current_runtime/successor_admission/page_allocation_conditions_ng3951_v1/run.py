import argparse,gzip,hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'source'))
import page_allocation as M
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve(strict=True)==p
 b=p.read_bytes();assert phys(s)==phys(p.lstat());return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def snap(paths):return[dict(path=str(p),physical=phys(p.lstat()),mode=p.stat().st_mode&511,**pin(read(p)))for p in paths]
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.fork','os.posix_spawn'))or event=='os.system':raise RuntimeError('source-only page proof forbids native execution')
 if event=='import'and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('source-only page proof forbids Torch oracle')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--phase',choices=('proof','full'),default='full');a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 sys.addaudithook(audit);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 own=sorted((R/'source').glob('*.py'))+sorted((R/'retained-upstream').glob('*.py'))+[Path(__file__),R/'ssa-extension-inverse.json',R/'PROOF.md',R/'source-capture.json']
 inputs=sorted([p for p in(R/'inputs/native').rglob('*')if p.is_file()]+own);before=snap(inputs);save(out/'inputs-before.json',enc(before))
 for f in own:save(out/'executed-sources'/f.relative_to(R),read(f))
 try:
  inverse=json.loads(read(R/'ssa-extension-inverse.json'));s=read(R/'source/ssa_paths.py').decode()
  assert pin(s.encode())==inverse['whole_extended']
  for old,new in reversed(inverse['edits']):assert s.count(new)==1;s=s.replace(new,old)
  assert s.encode()==read(R/'retained-upstream/ssa_paths.py')and pin(s.encode())==inverse['whole_original']
  N=R/'inputs/native';units={p.name:read(p)for p in(N/'units').glob('*.hepta')};runtime=read(N/'runtime.hepta');aggregate=read(N/'full-aggregate.hepta');manifest=read(N/'manifest.json')
  result=M.prove(units,runtime,aggregate,manifest);raw=enc(result);save(out/'proof.json',raw);save(out/'proof.json.gz',gzip.compress(raw,mtime=0))
  controls=None
  if a.phase=='full':
   import page_controls as K
   defs,res,exports,_,calls=M.linked(units,manifest);K.check(defs,res,exports,calls,out/'controls');controls=pin(read(out/'controls/report.json'))
  after=snap(inputs);assert before==after;save(out/'inputs-after.json',enc(after))
  report=dict(status=result['status'],phase=a.phase,proof=pin(raw),controls=controls,source_files=len(inputs),all_inputs_unchanged=True,caller_sites=4,whole_node_domain=65536,capacity_segments=2,native_executed=False,Torch_executed=False,source33_admitted=False,global_owner_induction=False,elapsed_seconds=time.monotonic()-start)
  save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.json',enc(dict(status='FAIL_PAGE_ALLOCATION_COMPOSITION',traceback=traceback.format_exc(),native_executed=False)));raise
if __name__=='__main__':main()

