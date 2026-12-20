#!/usr/bin/env python3
"""Fresh source-only history v2 proof with complete source and control custody."""
import argparse,gzip,hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'source'))
import history_release_effects as M

def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 p=p.absolute();s=p.lstat()
 assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve(strict=True)==p
 b=p.read_bytes();assert phys(s)==phys(p.lstat());return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def snap(paths):
 return[dict(path=str(p),physical=phys(p.lstat()),mode=stat.S_IMODE(p.stat().st_mode),**pin(read(p)))for p in paths]
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.fork','os.posix_spawn'))or event=='os.system':
  raise RuntimeError('source-only history proof forbids native execution')
 if event=='import'and(args[0]=='torch'or args[0].startswith('torch.')):
  raise RuntimeError('source-only history proof forbids Torch oracle')

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--basis',type=Path,default=R/'basis')
 p.add_argument('--output',type=Path,required=True)
 p.add_argument('--phase',choices=('proof','full'),default='full')
 a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 sys.addaudithook(audit);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 basis=a.basis.absolute();start=time.monotonic()
 own=sorted((R/'source').glob('*.py'))+sorted((R/'retained-upstream').glob('*'))+sorted((R/'retained-history').glob('*'))+[Path(__file__).absolute(),R/'prepare_sources.py',R/'PROOF.md',R/'source-capture.json',R/'basis-recovery.json']
 selected=sorted((R/'inputs').glob('*.hepta'))
 native=sorted(p for p in basis.rglob('*')if p.is_file())
 assert len(native)==34 and len(selected)==15 and len({str(p)for p in own+selected+native})==len(own+selected+native)
 inputs=sorted(own+selected+native);before=snap(inputs);save(out/'inputs-before.json',enc(before))
 for f in own:save(out/'executed-sources'/f.relative_to(R),read(f))
 for f in selected:save(out/'executed-sources'/f.relative_to(R),read(f))
 try:
  inverse=json.loads(read(R/'retained-upstream/ssa-cutpoint-derivation.json'))
  extended=read(R/'source/ssa_paths.py');assert pin(extended)==inverse['extended']
  previous=extended.decode()
  for old,new in reversed(inverse['whole_replacements']):
   assert previous.count(new)==1
   previous=previous.replace(new,old)
  assert previous.encode()==read(R/'retained-upstream/ssa_paths.py')
  save(out/'ssa-inverse.json',enc(dict(status='PASS_WHOLE_SSA_CUTPOINT_INVERSE',extended=pin(extended),predecessor=pin(previous.encode()),whole_replacements=len(inverse['whole_replacements']),original_guard_budgets_unchanged=True)))
  units={p.name:read(p)for p in sorted((basis/'units').glob('*.hepta'))}
  manifest=read(basis/'manifest.json');runtime=read(basis/'runtime.hepta');aggregate=read(basis/'full-aggregate.hepta')
  defs,res,exports,unit_rows,calls=M.linked(units,manifest)
  capture=json.loads(read(R/'source-capture.json'));bound=[]
  assert [r['function']for r in capture['exact_selected_bodies']]==list(M.SELECTED)
  for name,row in zip(M.SELECTED,capture['exact_selected_bodies']):
   body=defs[exports[name]];assert read(R/'inputs'/(name+'.hepta'))==body
   expected=dict(function=name,unit=exports[name][0],**pin(body));assert row==expected;bound.append(expected)
  assert capture['projected']==pin(runtime)and capture['aggregate']==pin(aggregate)and capture['manifest']==pin(manifest)and capture['compiled_units']==unit_rows
  save(out/'exact-sources-bound.json',enc(dict(status='PASS_ALL_FIFTEEN_COMPLETE_SOURCE_BINDINGS',rows=bound,compiled_units=unit_rows)))
  result=M.prove(units,runtime,aggregate,manifest);raw=enc(result)
  save(out/'proof.json',raw);save(out/'proof.json.gz',gzip.compress(raw,mtime=0))
  controls={}
  if a.phase=='full':
   import check_history_controls as K
   import check_history_v2_controls as K2
   import check_layout_controls as KL
   k=K.check(defs,res,exports,out/'original-controls')
   k2=K2.check(defs,res,exports,out/'new-controls')
   kl=KL.check(out/'layout-controls')
   assert(k['controls'],k2['controls'],kl['controls'])==(18,16,26)
   for name in('original-controls','new-controls','layout-controls'):
    controls[name]=pin(read(out/name/'report.json'))
   assert controls['original-controls']==dict(bytes=12366,sha256='b09dc4f82c603a0f686c264fa290f20be2f95ea025078cdbfcc7bb5316c280ac')
  after=snap(inputs);assert before==after;save(out/'inputs-after.json',enc(after))
  report=dict(schema='heptatorch.history-release-v2.execution.v1',status=result['status'],phase=a.phase,proof=pin(raw),controls=controls,source_files=len(inputs),all_input_physical_identities_bytes_modes_unchanged=True,complete_hia_bodies=15,rebind_segments=3,rebind_blocks=result['rebind']['whole_blocks'],semantic_source_controls=34,layout_controls=26,actual_control_count=60 if a.phase=='full'else 0,raw_v1_custody_incomplete=True,old_v1_claim_requalified=False,native_executed=False,Torch_executed=False,source33_admitted=False,global_memory_induction_complete=False,whole_original35_qualified=False,default_runtime_promoted=False,elapsed_seconds=time.monotonic()-start)
  save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  failure=dict(status='FAIL_HISTORY_RELEASE_V2_ATTEMPT',traceback=traceback.format_exc(),native_executed=False,Torch_executed=False,source33_admitted=False,elapsed_seconds=time.monotonic()-start)
  try:
   after=snap(inputs);failure['all_inputs_unchanged']=before==after;save(out/'inputs-after-failure.json',enc(after))
  except BaseException:failure['input_readback_exception']=traceback.format_exc()
  save(out/'failure.json',enc(failure));raise
if __name__=='__main__':main()

