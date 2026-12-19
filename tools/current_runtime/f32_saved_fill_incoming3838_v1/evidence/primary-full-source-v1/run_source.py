#!/usr/bin/env python3
"""Reconstruct both full source deltas and execute all original grammar gates.

This independent local source gate does not replace the pending physical J
admission or any cold/native/numerical qualification.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback

PARENT=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
PREVIOUS=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
LOCKS={
 'parent':('source-lock.json',36,dict(bytes=6642,sha256='85669a995eb81f688ee532f1d162ae4d097ed92978286a71a53db399d60c95bd')),
 'joint':('stage-lock.json',34,dict(bytes=5904,sha256='12550ccb9bbef4db531eec58fd4ccba32768e89adbcb3fc910224ea849bcbaea')),
 'incoming':('source-lock.json',12,dict(bytes=1757,sha256='4cdcbf94bbe775cc11ec01536878cb80841bb40626dc4ba412d1990fe4dd3da1')),
 'verifier':('source-lock.json',16,dict(bytes=2952,sha256='1b14e12a02b89ec1157b99ea7b67840531a88454e3eb546c6739ff6f840a5be7')),
}

def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,'complete output readback')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source Python')
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('parent','parent-source-package','joint-package','incoming-package','verifier-package','parent-admission-original','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);ledger={};audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith(('subprocess','os.exec','os.spawn'))or event in ('os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp'):
   audit['process_attempts']+=1;raise RuntimeError('source-only process attempt')
  if event=='import'and args and str(args[0]).split('.')[0]=='torch':
   audit['Torch_import_attempts']+=1;raise RuntimeError('source-only Torch attempt')
 sys.addaudithook(hook)
 def read(path,want=None,mode=0o644):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'complete ordinary fixed-mode input '+str(path));raw=path.read_bytes()
  need(ident(s)==ident(path.lstat())and len(raw)==s.st_size,'stable full source input')
  if want is not None:need(pin(raw)=={k:want[k]for k in ('bytes','sha256')},'complete expected input '+str(path))
  row=dict(**pin(raw),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row,'same complete input throughout')
  ledger[key]=row;return raw
 def module(path,name,want=None):
  read(path,want);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
 def closed(root,key):
  lockname,count,want=LOCKS[key];lock=json.loads(read(root/lockname,want));names={r['path']for r in lock['files']}|{lockname}
  need(len(names)==count and len(lock['files'])==count-1,'complete original source population')
  need(not any(q.is_symlink()for q in root.rglob('*'))and{q.relative_to(root).as_posix()for q in root.rglob('*')if q.is_file()}==names,'whole closed source tree')
  for row in lock['files']:read(root/row['path'],row,row.get('mode',0o644))
 try:
  read(Path(__file__))
  for key,root in [('parent',a.parent_source_package),('joint',a.joint_package),('incoming',a.incoming_package),('verifier',a.verifier_package)]:closed(root,key)
  before=read(a.parent,PARENT)
  historical=json.loads(read(a.parent_admission_original,dict(bytes=1970697,sha256='4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b')))
  J=module(a.verifier_package/'admission.py','local3838_unchanged_original_source_verifiers',dict(bytes=37773,sha256='1d14166225ca91b21ebbe0aa1ed6764631a942559011acce868f8ac2d56dc039'))
  source_check=module(a.verifier_package/'source_check.py','local3838_original_admission_source_inverses');source_controls=source_check.validate()
  C37=module(a.joint_package/'compose.py','local3838_complete3837_composer');joint=C37.compose(a.parent,out/'joint3837')
  previous=read(out/'joint3837/aggregate.hepta',PREVIOUS)
  C38=module(a.incoming_package/'graft.py','local3838_complete_counter_graft');graft=C38.compose(out/'joint3837/aggregate.hepta',out/'joint3838')
  candidate=read(out/'joint3838/aggregate.hepta')
  G,frozen=J.explicit_functions(read(a.parent_source_package/'compose.py',J.COMPOSER).decode(),a.parent_source_package,read)
  need(frozen==historical['frozen_source_functions'],'all eight original source verifier bodies equal frozen actual report')
  checkers=a.parent_source_package/'basis/metadata3815/checkers'
  D=module(checkers/'basis-dense-builder.py','local3838_original_dense_parser',dict(bytes=18770,sha256='46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'))
  C=module(checkers/'basis-source-checker.py','local3838_original_full_grammar');S=module(checkers/'basis-ssa-slot-checker.py','local3838_original_ssa')
  checks=[]
  for raw,functions,calls in [(before,3836,42822),(previous,3837,42849),(candidate,3838,42858)]:
   result=G.checked_math(raw,D,C,S)
   need(result==dict(functions=functions,calls=calls,highest_ssa_slot=1504,complete_original_parser_and_all_function_checks=True,complete_call_DAG=True),'complete original parser/SSA/ABI/DAG and call count')
   checks.append(result)
  need(checks[1]==historical['source_checks'],'full previous source gate equals actual original result')
  old=read(a.incoming_package/'before-metadata.hepta');new=read(a.incoming_package/'metadata.hepta');helper=read(a.incoming_package/'incoming.hepta')
  need(candidate.endswith(helper)and candidate[:-len(helper)].count(new)==1 and candidate[:-len(helper)].replace(new,old,1)==previous,'complete3838 reverse to3837')
  oldincoming=read(a.incoming_package/'before-incoming.hepta');need(before.count(oldincoming)==previous.count(oldincoming)==candidate.count(oldincoming)==1,'old incoming validator whole body unchanged')
  before_defs,_=G.exact_definitions(previous,D);after_defs,_=G.exact_definitions(candidate,D)
  need(set(after_defs)-set(before_defs)=={'f32savedfill3838_incoming_valid'}and[n for n in before_defs if before_defs[n]!=after_defs[n]]==['f32savedfill3836_metadata'],'one complete replacement and one added helper only')
  focus=graft['focused_source'];need(focus['census']['cases']==977 and focus['metadata_domain']['cases']==2280 and len(focus['negative_controls'])==9 and len(focus['creation_counter_writer_models'])==8,'all complete counter-source partitions and rejection controls')
  for path,row in list(ledger.items()):read(Path(path),row,row['mode'])
  need(audit==dict(process_attempts=0,Torch_import_attempts=0),'current source-only audit')
  report=dict(schema='heptatorch.joint3838.primary.full-source.v1',status='PASS_COMPLETE_GRAFT_AND_ORIGINAL_SOURCE_GATES_ONLY',parent=PARENT,previous=PREVIOUS,source=pin(candidate),functions=3838,source_checks=checks,original_source_function_pins=frozen,unchanged_previous_functions=3836,whole_component_and_both_parent_inverses=True,old_counter_validator_unchanged=True,focused_source=focus,original_admission_source_controls=source_controls,previous_graft=pin(read(out/'joint3837/graft-report.json')),graft=pin(read(out/'joint3838/graft-report.json')),inputs=ledger,all_inputs_rechecked=True,audit=audit,physical_parent_admission_pending=True,projection_capacity_pending=True,paired_native_pending=True,original84_qualified=False,original14_qualified=False,original35_qualified=False,native_executed=False,Torch_executed=False)
  save(out/'source-report.json',encode(report));print(json.dumps({k:report[k]for k in ('status','source','functions','source_checks','audit')},sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.json',encode(dict(status='FAIL',error=traceback.format_exc(),inputs=ledger,audit=audit)));raise
if __name__=='__main__':main()
