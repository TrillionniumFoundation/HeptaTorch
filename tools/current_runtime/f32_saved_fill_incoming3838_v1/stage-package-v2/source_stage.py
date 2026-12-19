#!/usr/bin/env python3
"""Complete actual3837 parent admission followed by one reversible incoming-counter correction."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
PARENT_IMAGE=dict(bytes=13361152,sha256='c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25')
PARENT_J_LOCK=dict(bytes=2952,sha256='1b14e12a02b89ec1157b99ea7b67840531a88454e3eb546c6739ff6f840a5be7')
PARENT_J=dict(bytes=37773,sha256='1d14166225ca91b21ebbe0aa1ed6764631a942559011acce868f8ac2d56dc039')
PARENT_ADMISSION=dict(bytes=1970697,sha256='4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,v):
 with p.open('x')as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
 p.chmod(0o644)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source interpreter');os.umask(0o022)
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('parent-source-root','parent-build-root','parent-source-package','parent-admission-package','basis','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);ledger={};audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith('subprocess')or event in('os.system','os.posix_spawn','os.fork','os.forkpty'):
   audit['process_attempts']+=1;raise RuntimeError('source stage cannot execute compiler/native processes')
  if event=='import'and args and(str(args[0])=='torch'or str(args[0]).startswith('torch.')):
   audit['Torch_import_attempts']+=1;raise RuntimeError('source stage cannot import Torch')
 sys.addaudithook(hook)
 def read(path,want=None,mode=0o644):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'ordinary single-link exact-mode input '+str(path));b=path.read_bytes()
  need(ident(s)==ident(path.lstat())and len(b)==s.st_size,'whole physical identity unchanged')
  if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole expected input '+str(path))
  row=dict(**pin(b),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row,'same complete input throughout')
  ledger[key]=row;return b
 def callback(path):
  mode=stat.S_IMODE(Path(path).lstat().st_mode);need(mode in(0o644,0o500),'original ordinary/executable modes');return read(path,mode=mode)
 def closed(root,lock_name,want=None,count=None):
  lock=json.loads(read(root/lock_name,want));rows=lock['files'];names={r['path']for r in rows}|{lock_name}
  need(not any(p.is_symlink()for p in root.rglob('*'))and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'whole closed input source package')
  if count is not None:need(len(names)==count,'exact complete source population')
  for row in rows:read(root/row['path'],row,row.get('mode',0o644))
  return lock
 try:
  closed(HERE,'stage-lock.json');closed(a.parent_admission_package,'source-lock.json',PARENT_J_LOCK,16)
  read(a.parent_admission_package/'admission.py',PARENT_J)
  J=module(a.parent_admission_package/'admission.py','joint3838_unchanged_complete3837_parent_admission')
  ParentCheck=module(a.parent_admission_package/'source_check.py','joint3838_original_parent_source_inverse_controls');ParentCheck.validate()
  parent=J.admit(a.parent_source_root,a.parent_build_root,a.basis,callback,source_package=a.parent_source_package)
  need(parent['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and parent['source']==PARENT and parent['native']==PARENT_IMAGE and parent['units']==31 and parent['products_per_side']==66 and parent['processes']==64,'complete actual original source/capacity/paired parent')
  need('audit'not in parent and audit==dict(process_attempts=0,Torch_import_attempts=0),'original admit API and current owned audit scopes')
  api_raw=(json.dumps(parent,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();need(pin(api_raw)==dict(bytes=1970621,sha256='386eab80f96df8db36fcfd1e4fc51557b8770ddd0a6856a24224157c6d7ddcda'),'entire original actual API payload before CLI audit attachment')
  parent=dict(parent,audit=dict(audit))
  parent_raw=(json.dumps(parent,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();need(pin(parent_raw)==PARENT_ADMISSION,'entire parent readback equals original actual admission')
  save(out/'parent-admission.json',parent)
  Graft=module(HERE/'component/graft.py','joint3838_whole_counter_component');graft=Graft.compose(a.parent_source_root/'grafted/aggregate.hepta',out/'grafted')
  candidate=read(out/'grafted/aggregate.hepta');before=read(a.parent_source_root/'grafted/aggregate.hepta',PARENT)
  old=read(HERE/'component/before-metadata.hepta');new=read(HERE/'component/metadata.hepta');helper=read(HERE/'component/incoming.hepta')
  need(candidate.endswith(helper)and candidate.count(new)==1 and candidate[:-len(helper)].replace(new,old,1)==before,'whole successor forward and parent inverse')
  original_source_request=parent['complete3837_source_capacity_evidence']['complete_source_phase_request'];argv=original_source_request['argv'];names=['--parent-source-root','--parent-build-root','--parent-source-package','--basis','--current-body-capture','--output']
  need(len(argv)==17 and argv[5::2]==names,'whole original3837 source request');args=dict(zip(argv[5::2],argv[6::2]));package=Path(args['--parent-source-package']).resolve(strict=True)
  G,frozen=J.explicit_functions(read(package/'compose.py',J.COMPOSER).decode(),package,read)
  checkers=package/'basis/metadata3815/checkers';D=module(checkers/'basis-dense-builder.py','incoming3838_original_dense');C=module(checkers/'basis-source-checker.py','incoming3838_original_grammar');S=module(checkers/'basis-ssa-slot-checker.py','incoming3838_original_ssa')
  prior=G.checked_math(before,D,C,S);checked=G.checked_math(candidate,D,C,S)
  need(prior==parent['source_checks']and frozen==parent['frozen_source_functions'],'complete original grammar and verifier function equality')
  need(checked==dict(calls=42858,complete_call_DAG=True,complete_original_parser_and_all_function_checks=True,functions=3838,highest_ssa_slot=1504),'all original complete3838 source gates and9 additional calls')
  need(checked['calls']==prior['calls']+9 and checked['highest_ssa_slot']==prior['highest_ssa_slot']<=2047,'unchanged SSA ceiling and exact call delta')
  focused=graft['focused_source'];need(focused['census']['cases']==977 and focused['metadata_domain']['cases']==2280 and len(focused['negative_controls'])==9 and len(focused['creation_counter_writer_models'])==8,'all new full counter-source model partitions and negative controls')
  save(out/'focused-source-report.json',focused)
  for path,row in list(ledger.items()):read(Path(path),row,row['mode'])
  need(audit==dict(process_attempts=0,Torch_import_attempts=0),'no process or Torch in source gate')
  report=dict(schema='heptatorch.joint3838.incoming-counter.complete-source.v1',status='PASS_COMPLETE_CURRENT_PARENT_AND_FULL_SUCCESSOR_SOURCE',parent=PARENT,source=pin(candidate),functions=3838,unchanged_functions=3836,changed_functions=['f32savedfill3836_metadata'],added_functions=['f32savedfill3838_incoming_valid'],whole_component_projections=True,whole_parent_source_inverse=True,parent_original_admission=PARENT_ADMISSION,parent_source_checks=prior,source_checks=checked,original_source_function_pins=frozen,focused_source=pin((out/'focused-source-report.json').read_bytes()),graft_report=pin((out/'grafted/graft-report.json').read_bytes()),original_limits=parent['original_limits'],original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,inputs=ledger,all_inputs_bytes_modes_and_identity_rechecked=True,audit=audit,original_fill_reshape_and17_parent_predicates_preserved=True,original_saved_version_no_grad_writers_unchanged=True,old_incoming_validator_unchanged=True,projection_and_capacity_pending=True,paired_native_pending=True,Torch_executed=False,native_executed=False,original84_qualified=False,original14_qualified=False,original35_qualified=False)
  save(out/'source-admission.json',report);print(json.dumps({k:report[k]for k in('status','parent','source','functions','source_checks','audit')},sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.json',dict(status='FAIL_SOURCE_STAGE',error=traceback.format_exc(),audit=audit,inputs=ledger));raise
if __name__=='__main__':main()
