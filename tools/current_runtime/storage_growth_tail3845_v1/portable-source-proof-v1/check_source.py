"""Verify the complete portable3845 source and all original orchestrator inverses."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def function(raw,name):
 tree=ast.parse(raw);matches=[n for n in ast.walk(tree)if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name]
 need(len(matches)==1,'one entire function '+name);return ast.get_source_segment(raw.decode(),matches[0])
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated whole source gate')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repository',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 repo=a.repository.resolve(strict=True);need(not a.output.exists(),'new source report');ledger={};raws={}
 def read(path,want=None):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,'whole ordinary source')
  raw=path.read_bytes();need(identity(s)==identity(path.lstat())and len(raw)==s.st_size,'whole stable source')
  if want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole frozen source '+str(path))
  row=dict(**pin(raw),mode=420,physical=identity(s));key=str(path.resolve());need(key not in ledger or ledger[key]==row,'same source physical identity')
  ledger[key]=row;raws[key]=raw
  if path.suffix=='.py':ast.parse(raw)
  return raw
 audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event in('subprocess.Popen','os.system','os.posix_spawn','os.exec','os.spawn'):
   audit['process_attempts']+=1;raise AssertionError('source-only gate cannot execute processes')
  if event=='import'and str(args[0]).split('.')[0]=='torch':
   audit['Torch_import_attempts']+=1;raise AssertionError('source-only gate cannot import Torch')
 sys.addaudithook(hook)
 for package,expected in [('portable-chain-preparation-v1',{'prepare.py','basis-prepare3844.py','prepare-inverse.json','source-lock.json'}),
                          ('portable-current-stage-v1',{'build.py','current-inputs.json','README.md','source-lock.json'}),
                          ('portable-retain800',{'build.py','candidate.json','README.md','source-lock.json'})]:
  root=ROOT/package;need(not any(p.is_symlink()for p in root.rglob('*'))and{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==expected,'complete four-file entry '+package)
  lock=json.loads(read(root/'source-lock.json'));need(len(lock['files'])==3 and{r['path']for r in lock['files']}==expected-{'source-lock.json'},'entire entry lock')
  for row in lock['files']:need(row['mode']==420,'fixed entry mode');read(root/row['path'],row)
 prepare=module(ROOT/'portable-chain-preparation-v1/prepare.py','source_only_portable3845_prepare');self_gate=prepare.validate_self()
 records={}
 for label,original,current,proof in [
  ('preparer',ROOT/'portable-chain-preparation-v1/basis-prepare3844.py',ROOT/'portable-chain-preparation-v1/prepare.py',ROOT/'portable-chain-preparation-v1/prepare-inverse.json'),
  ('current-stage',HERE/'basis-current-stage3844.py',ROOT/'portable-current-stage-v1/build.py',HERE/'current-stage-inverse.json'),
  ('public-entry',HERE/'basis-public3844.py',ROOT/'portable-retain800/build.py',HERE/'public-entry-inverse.json')]:
  before=read(original);after=read(current);inv=json.loads(read(proof));got=prepare.verify_edits(before,after,inv['edits']);need(got==inv,'whole original/current '+label);records[label]=dict(original=pin(before),current=pin(after),edits=len(inv['edits']),whole_inverse=True)
  helpers={'preparer':['need','pin','encoded','identity','read','save','module','names','changed','admitted'],
           'current-stage':['need','pin','identity','encoded','save','module','relative','read','phase'],
           'public-entry':['need','pin','physical','encoded','relative','save','module','read','phase','admitted']}[label]
  for name in helpers:need(function(before,name)==function(after,name),'complete unchanged original helper '+label+'/'+name)
 old_stage=module(HERE/'basis-current-stage3844.py','source_only_old_current_stage');stage=module(ROOT/'portable-current-stage-v1/build.py','source_only_new_current_stage')
 old_top=module(HERE/'basis-public3844.py','source_only_old_public_top');top=module(ROOT/'portable-retain800/build.py','source_only_new_public_top')
 need(stage.BAD==old_stage.BAD==top.BAD==old_top.BAD and stage.SUPERVISOR==old_stage.SUPERVISOR==top.SUPERVISOR==old_top.SUPERVISOR,'all unchanged original supervisor/refusal predicates')
 need(top.LIMITS==old_top.LIMITS and len(top.LIMITS)==14,'all14 original limits')
 need(top.PARENT_STAGE_BUDGETS=={k:v['timeout']for k,v in old_top.STAGES.items()}and top.STAGES['parent3844']['timeout']==sum(top.PARENT_STAGE_BUDGETS.values())
  and top.STAGES['current3845']['timeout']==old_top.STAGES['current3844']['timeout']==7200,'all exact original phase budgets')
 config=json.loads(read(ROOT/'portable-retain800/candidate.json'));stage_config=json.loads(read(ROOT/'portable-current-stage-v1/current-inputs.json'))
 need(len(config['repository_inputs'])==726 and len(stage_config['repository_inputs'])==179,'complete fixed repository populations')
 top_rows={r['path']:r for r in config['repository_inputs']};need(len(top_rows)==726,'no duplicate repository inputs')
 for row in config['repository_inputs']:
  path=Path(row['path']);need(not path.is_absolute()and'..'not in path.parts,'bounded source path');raw=read(repo/path,row)
  need(row['mode']==420 and hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()==row['git_blob'],'complete Git blob and mode')
 for row in stage_config['repository_inputs']:need(top_rows[row['path']]==row,'every current input is wholly top-bound')
 parent_root=repo/'tools/current_runtime/float_cumprod3844_v1/portable-retain800'
 need(read(parent_root/'build.py')==read(HERE/'basis-public3844.py'),'entire original parent public entry unchanged')
 parent_config=json.loads(read(parent_root/'candidate.json'));need(len(parent_config['repository_inputs'])==539,'complete original parent source population')
 for row in parent_config['repository_inputs']:need(top_rows[row['path']]==row,'all539 parent inputs unchanged')
 template=repo/stage_config['template'];_,template_gate=prepare.full_template(template);need(template_gate['source_files']==175,'all175 frozen source readers and controls actually executed')
 source_contract=stage_config['source'];native_contract=stage_config['native']
 need(stage.SOURCE==top.SOURCE==prepare.SOURCE==source_contract and stage.NATIVE==top.NATIVE==prepare.NATIVE==native_contract,'all exact source/native identities')
 negative=[]
 original=read(HERE/'basis-current-stage3844.py');actual=read(ROOT/'portable-current-stage-v1/build.py');proof=json.loads(read(HERE/'current-stage-inverse.json'))
 for label,before,after,edits in [
  ('changed-original-body',original+b'\n',actual,proof['edits']),
  ('changed-current-body',original,actual+b'\n',proof['edits']),
  ('missing-last-inverse',original,actual,proof['edits'][:-1]),
  ('changed-inverse-occurrence',original,actual,[dict(proof['edits'][0],occurrences=2),*proof['edits'][1:]])]:
  try:prepare.verify_edits(before,after,edits)
  except ValueError:negative.append(label)
  else:raise AssertionError('invalid inverse accepted: '+label)
 need(len(negative)==4,'all inverse refusal controls')
 for path,row in list(ledger.items()):need(read(path,row)==raws[path],'every complete input unchanged at end')
 need(audit==dict(process_attempts=0,Torch_import_attempts=0),'source gate zero execution audit')
 result=dict(schema='heptatorch.portable3845.public-source-gate.v1',status='PASS_COMPLETE_PUBLIC_SOURCE_AND_ALL_ORIGINAL_ORCHESTRATOR_INVERSES_ONLY',
  source=source_contract,native=native_contract,repository_inputs=726,current_repository_inputs=179,preparer_source_gate=self_gate,whole_file_inverses=records,
  unchanged_original_parent_repository_inputs=539,complete175_template_gate=template_gate,negative_controls=negative,inputs=ledger,
  all14_original_limits_preserved=True,all_original_phase_budgets_preserved=True,audit=audit,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,original35_qualified=False)
 a.output.parent.mkdir(parents=True,exist_ok=True);raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with a.output.open('xb')as stream:stream.write(raw)
 a.output.chmod(420);need(a.output.read_bytes()==raw,'whole source report output')
 print(json.dumps(dict(status=result['status'],report=pin(raw),whole_file_inverses=records,negative_controls=negative,audit=audit),sort_keys=True),flush=True)
if __name__=='__main__':main()
