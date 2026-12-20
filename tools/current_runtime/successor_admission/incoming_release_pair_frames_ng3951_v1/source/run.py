"""Run the complete conditional release/caller proof and whole-source controls."""
import argparse,gc,gzip,json,os,stat,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'source'))
import release_pair_frames as M
from ssa_paths import linked,unit_parse,need,pin
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=phys(p);need(stat.S_ISREG(a[2])and a[3]==1,'ordinary complete source input');b=p.read_bytes();need(phys(p)==a,'stable complete input read');return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'complete saved bytes')
def snap(paths):return[dict(path=str(p),physical=phys(p),mode=stat.S_IMODE(p.lstat().st_mode),**pin(read(p)))for p in paths]
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.fork','os.posix_spawn'))or event=='os.system':raise RuntimeError('source proof forbids target execution')
 if event=='import'and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('source proof forbids Torch')
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);a.add_argument('--phase',choices=('proof','full'),default='full');args=a.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated source assertions and no bytecode writes')
 out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit);start=time.monotonic()
 own=sorted((R/'source').rglob('*.py'))+[R/n for n in('run.py','controller.py','prepare.py','discover.py','source-capture.json','workspace-copy-capture.json','upstream-git-capture.json')]
 paths=sorted([p for p in(R/'inputs').rglob('*')if p.is_file()]+own);before=snap(paths);save(out/'inputs-before.json',enc(before))
 for p in own:save(out/'executed-source'/p.relative_to(R),read(p))
 try:
  N=R/'inputs/native';runtime=read(N/'runtime.hepta');aggregate=read(N/'full-aggregate.hepta');manifest=read(N/'manifest.json')
  need(pin(runtime)['sha256']==M.RF.C.ACTUAL and pin(aggregate)['sha256']==M.RF.C.FULL,'complete fixed NG native source identities')
  definitions,resolutions,exports,units,calls=linked({p.name:read(p)for p in(N/'units').glob('*.hepta')},manifest)
  projected=unit_parse(runtime)[0];need(len(projected)==3747 and all(n in exports and b==definitions[exports[n]]for n,b in projected.items()),'all projected functions match the actual complete compiled units')
  result=M.prove(definitions,resolutions,exports,R);result.update(whole_projected=pin(runtime),whole_aggregate=pin(aggregate),manifest=pin(manifest),compiled_units=units,all_projected_bodies_match_compiled_units=True)
  raw=enc(result);save(out/'proof.json',raw);save(out/'proof.json.gz',gzip.compress(raw,mtime=0));proofpin=pin(raw);status=result['status'];del result,raw;gc.collect();controls=None
  if args.phase=='full':
   import release_pair_controls
   controls=release_pair_controls.run(definitions,resolutions,exports,out/'controls')
  after=snap(paths);save(out/'inputs-after.json',enc(after));need(before==after,'all complete inputs physically unchanged')
  report=dict(status=status,phase=args.phase,proof=proofpin,controls=controls,source_inputs=len(paths),all_inputs_physically_unchanged=True,
   normal_release_helpers=2,generic_drop_helpers=1,source33_admitted=False,native_executed=False,global_owner_induction_complete=False,elapsed_seconds=time.monotonic()-start)
  save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException as e:save(out/'failure.json',enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
