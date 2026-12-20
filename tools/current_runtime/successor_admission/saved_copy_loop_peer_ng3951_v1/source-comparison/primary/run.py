"""Execute the full native-source slot contract, preserving all inputs and actual outputs."""
import argparse,gc,gzip,hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'source'))
import saved_loop_pairs as M
from ssa_paths import linked,unit_parse,need
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary input');b=p.read_bytes();need(phys(s)==phys(p.lstat()),'stable complete read');return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'complete saved bytes')
def snap(paths):return[dict(path=str(p),physical=phys(p.lstat()),mode=stat.S_IMODE(p.lstat().st_mode),**pin(read(p)))for p in paths]
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.fork','os.posix_spawn'))or event=='os.system':raise RuntimeError('source proof forbids native process execution')
 if event=='import'and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('source proof forbids Torch oracle')
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);a.add_argument('--phase',choices=('proof','full'),default='proof');args=a.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated source assertions')
 out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit);start=time.monotonic()
 own=sorted((R/'source').glob('*.py'))+[Path(__file__).resolve(),R/'source-capture.json'];paths=sorted([p for p in(R/'inputs/native').rglob('*')if p.is_file()]+own)
 before=snap(paths);save(out/'inputs-before.json',enc(before))
 for p in own:save(out/'executed-source'/p.relative_to(R),read(p))
 try:
  N=R/'inputs/native';runtime=read(N/'runtime.hepta');aggregate=read(N/'full-aggregate.hepta');manifest=read(N/'manifest.json')
  need(pin(runtime)['sha256']=='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'and pin(aggregate)['sha256']=='7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235','complete pinned native sources')
  definitions,resolutions,exports,units,calls=linked({p.name:read(p)for p in(N/'units').glob('*.hepta')},manifest)
  projected=unit_parse(runtime)[0];need(len(projected)==3747 and all(name in exports and body==definitions[exports[name]]for name,body in projected.items()),'all projected definitions equal full compiled units')
  result=M.prove(definitions,resolutions,exports);result.update(whole_projected=pin(runtime),whole_aggregate=pin(aggregate),manifest=pin(manifest),compiled_units=units,all_projected_bodies_match_compiled_units=True)
  raw=enc(result);save(out/'proof.json',raw);save(out/'proof.json.gz',gzip.compress(raw,mtime=0));controls=None
  proof_pin=pin(raw);result_status=result['status'];function_count=len(result['functions']);rank_cases=sum(len(x['loop']['all_five_rank_cases'])for x in result['functions']);rank_functions=len(result['complete_constructor_rank_bound']['complete_functions'])
  del result,raw;gc.collect()
  if args.phase=='full':
   import saved_loop_controls
   controls=saved_loop_controls.run(definitions,resolutions,exports,out/'controls')
  after=snap(paths);save(out/'inputs-after.json',enc(after));need(before==after,'all complete inputs unchanged')
  report=dict(status=result_status,proof=proof_pin,controls=controls,source_inputs=len(paths),all_inputs_physically_unchanged=True,phase=args.phase,selected_saved_functions=function_count,copy_loop_rank_cases=rank_cases,high_rank_return_functions=rank_functions,source33_admitted=False,native_executed=False,global_memory_induction_complete=False,elapsed_seconds=time.monotonic()-start)
  save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException as e:
  save(out/'failure.json',enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()

