#!/usr/bin/env python3
"""Full current3836 parent admission, two whole component projections and all original grammar/SSA/ABI/DAG checks."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback,zlib
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,v):
 with p.open('x')as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
 p.chmod(0o644)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated checked Python')
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('parent-source-root','parent-build-root','parent-source-package','basis','current-body-capture','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);ledger={};audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith('subprocess')or event in('os.system','os.posix_spawn','os.fork','os.forkpty'):
   audit['process_attempts']+=1;raise RuntimeError('source stage cannot launch native/compiler processes')
  if event=='import'and args and(str(args[0])=='torch'or str(args[0]).startswith('torch.')):
   audit['Torch_import_attempts']+=1;raise RuntimeError('source stage cannot import Torch')
 sys.addaudithook(hook)
 def read(path,want=None,mode=0o644):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'complete stable ordinary input '+str(path));raw=path.read_bytes()
  need(ident(path.lstat())==ident(s)and len(raw)==s.st_size,'whole physical read stable')
  row=dict(**pin(raw),mode=mode,physical=ident(s));key=str(path.resolve())
  if want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole expected input '+key)
  if key in ledger:need(row==ledger[key],'same input identity and bytes throughout')
  ledger[key]=row;return raw
 def callback(path):
  path=Path(path);mode=stat.S_IMODE(path.lstat().st_mode);need(mode in(0o644,0o500),'original parent data/executable modes');return read(path,mode=mode)
 try:
  lock=json.loads(read(HERE/'stage-lock.json'));need(not any(q.is_symlink()for q in HERE.rglob('*')),'no stage source symlinks')
  need({q.relative_to(HERE).as_posix()for q in HERE.rglob('*')if q.is_file()}=={r['path']for r in lock['files']}|{'stage-lock.json'},'complete stage source closure')
  for row in lock['files']:read(HERE/row['path'],row)
  original_stage=read(HERE/'basis-source_stage.py');current_stage=read(HERE/'source_stage.py');stage_inverse=json.loads(read(HERE/'portable-stage-inverse.json'))
  need(pin(original_stage)==stage_inverse['original']and pin(current_stage)==stage_inverse['derived'],'whole portable source stage identities')
  restored_stage=current_stage
  for edit in reversed(stage_inverse['changes']):
   old_text=edit['before'].encode();new_text=edit['after'].encode();need(restored_stage.count(new_text)==edit['count'],'complete portable stage inverse count');restored_stage=restored_stage.replace(new_text,old_text)
  need(restored_stage==original_stage,'whole source stage restores exact original without removing any source gate')
  old=read(HERE/'parent-admission/basis-admission-v1.py');actual=read(HERE/'parent-admission/admission.py');d=json.loads(read(HERE/'parent-admission/admission-v1-inverse.json'))
  need(pin(old)==d['original']and pin(actual)==d['derived'],'whole original parent admission identities');text=old
  for e in d['changes']:
   x=e['before'].encode();y=e['after'].encode();need(text.count(x)==e['count'],'whole original forward count');text=text.replace(x,y)
  need(text==actual,'whole original admission forward')
  for e in reversed(d['changes']):
   x=e['before'].encode();y=e['after'].encode();need(text.count(y)==e['count'],'whole original reverse count');text=text.replace(y,x)
  need(text==old,'whole original admission reverse')
  A=module(HERE/'parent-admission-retain800/admission.py','f64reshape113_complete_original3836_parent_admission')
  parent=A.admit(a.parent_source_root,a.parent_build_root,a.basis,callback,source_package=a.parent_source_package)
  need(parent['source']==dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')and parent['units']==31 and parent['products_per_side']==66 and parent['processes']==64,'complete original parent31/66x2/64 admission')
  save(out/'parent-admission.json',parent)
  Graft=module(HERE/'compose.py','joint3837_complete_component_composition');graft=Graft.compose(a.parent_source_root/'aggregate.hepta',out/'grafted')
  candidate=read(out/'grafted/aggregate.hepta');before=read(a.parent_source_root/'aggregate.hepta',Graft.PARENT)
  fill_old=read(HERE/'fill/before-admit.hepta');fill_new=read(HERE/'fill/admit.hepta');helper=read(HERE/'fill/f32savedfill3836_metadata.hepta')
  old_body=read(HERE/'reshape/before-to_command.hepta');new_body=read(HERE/'reshape/to_command.hepta')
  need(candidate.endswith(helper)and candidate.count(new_body)==candidate.count(fill_new)==1 and candidate[:-len(helper)].replace(fill_new,fill_old,1).replace(new_body,old_body,1)==before,'whole two-target source reversible to admitted exact parent')
  need(graft['both_component_projections_whole_equal']and graft['both_composition_orders_whole_equal'],'complete independent component projections')
  package=a.parent_source_package.resolve(strict=True)
  G,frozen=A.explicit_functions(read(package/'compose.py',A.COMPOSER).decode(),package,read)
  checkers=package/'basis/metadata3815/checkers'
  D=module(checkers/'basis-dense-builder.py','f64reshape113_original_dense')
  C=module(checkers/'basis-source-checker.py','f64reshape113_original_source')
  S=module(checkers/'basis-ssa-slot-checker.py','f64reshape113_original_ssa')
  checked=G.checked_math(candidate,D,C,S);need(checked['functions']==3837 and checked['complete_original_parser_and_all_function_checks']and checked['complete_call_DAG'],'all original source checks on entire successor')
  parent_checks=G.checked_math(before,D,C,S);need(parent_checks==parent['source_checks'],'same original complete parent source checker results')
  need(checked['calls']==parent_checks['calls']+27 and checked['highest_ssa_slot']==parent_checks['highest_ssa_slot']<=2047,'exact27 calls and original SSA slot ceiling')
  packed=read(a.current_body_capture,dict(bytes=425845,sha256='4aa2b6eda4caffec5340c0032a516216d3adebc95641fb585d159b8d3e72a911'))
  dec=zlib.decompressobj(31);raw=dec.decompress(packed,2447961)+dec.flush();need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==dict(bytes=2447960,sha256='7858813355c802f6c06164c532468bb0c72de9f79ed98d27552a32ce794255a1'),'complete original body capture gzip CRC/EOF/SHA')
  capture=out/'complete-current-body-capture.json';capture.write_bytes(raw);capture.chmod(0o644)
  K=module(HERE/'reshape/source_check.py','f64reshape113_focused_selector_controls');argv=sys.argv
  try:
   sys.argv=[str(HERE/'reshape/source_check.py'),'--package',str(HERE/'reshape'),'--actual-capture',str(capture),'--output',str(out/'focused-source-report.json')];K.main()
  finally:sys.argv=argv
  focus=json.loads(read(out/'focused-source-report.json'));need(focus['status']=='PASS_FOCUSED_SOURCE_ONLY'and focus['selector_partition']['selector_cases']==3780 and len(focus['semantic_negative_controls'])==4,'all focused source selectors and original refusals')
  KF=module(HERE/'fill/source_check.py','joint3837_complete_fill_selector_controls');fill_focus=KF.check()
  need(fill_focus['status']=='PASS_COMPLETE_SOURCE_AND_SELECTOR_PARTITIONS_ONLY'and fill_focus['admit_partition']['cases']==20160 and fill_focus['metadata_partition']['cases']==2560 and len(fill_focus['negative_controls'])==7,'complete fill predicates and seven controls')
  save(out/'fill-focused-source-report.json',fill_focus)
  for path,row in list(ledger.items()):read(Path(path),row,row['mode'])
  need(audit==dict(process_attempts=0,Torch_import_attempts=0),'no process or Torch in source gate')
  report=dict(schema='heptatorch.joint3837.fill-and-reshape.complete-source.v1',status='PASS_COMPLETE_CURRENT_PARENT_AND_FULL_SUCCESSOR_SOURCE',parent=Graft.PARENT,source=pin(candidate),functions=3837,changed_functions=graft['changed_functions'],added_functions=graft['added_functions'],unchanged_functions=3834,whole_component_projections=graft['both_component_projections_whole_equal'],fill_source=graft['fill_source'],reshape_source=graft['reshape_source'],fill_focused_source=pin((out/'fill-focused-source-report.json').read_bytes()),whole_parent_source_inverse=True,parent_original_admission=pin((out/'parent-admission.json').read_bytes()),parent_source_checks=parent_checks,source_checks=checked,original_all_AD_and_joint_controls_preserved=True,original_source_function_pins=frozen,focused_source=pin((out/'focused-source-report.json').read_bytes()),graft_report=pin((out/'grafted/graft-report.json').read_bytes()),original_limits=parent['original_limits'],original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,inputs=ledger,all_inputs_bytes_modes_and_identity_rechecked=True,audit=audit,projection_and_capacity_pending=True,paired_native_pending=True,Torch_executed=False,native_executed=False,original14_qualified=False,original35_qualified=False)
  save(out/'source-admission.json',report);print(json.dumps({k:report[k]for k in('status','parent','source','functions','source_checks','audit')},sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.json',dict(status='FAIL_SOURCE_STAGE',error=traceback.format_exc(),audit=audit,inputs=ledger));raise
if __name__=='__main__':main()
