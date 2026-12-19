#!/usr/bin/env python3
"""Read complete3837 source, original controls, source-only capacity, and every physical input."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat,sys
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
PARENT=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
PROJECTED=dict(bytes=11431630,sha256='3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899')
ORIGINAL_PROJECTION=dict(bytes=11424246,sha256='52d14ff69ab1d4a8299d34e725817eadb8dd0652c82e34b5f39416ea480bab04')
SOURCE_PROOF=dict(bytes=267121,sha256='7a98dd737c6620bddcd588383c368c13cc147c4d223719b024c82ec9f0d127ce')
SOURCE_LOCK=dict(bytes=8275,sha256='d7e1299b7f72bd0608407ad9847ad64d6b7650d6608058982c8f83a9694dfe0a')
PROJECTION_LOCK=dict(bytes=2889,sha256='ce9c7e1a07ddec2c76938a8e411bae20f69f79ef32130e3d2d674e635687bf25')
PREPARER_LOCK=dict(bytes=1331,sha256='6dc250cdefce70886cd2e0b5abdc08d6db84dbbce13e3e619b325c2acd49b0dd')
PREFLIGHT=dict(bytes=44784,sha256='5866e471f3f0170a4b983596d872747bc73edd4fe7f01ea02a6f4e06ae3dfb37')
SUPERVISED_PREFLIGHT=dict(bytes=2238,sha256='260ee9fc7364c897e39928471bce67538074c4ef4d48819cfb5a84d5aec8cea0')
STATUS_PROOF=dict(bytes=34346,sha256='02ec09f4480ea7e7d654af1a3262120c36e78342283043b7ad41d9d9a3d49f06')
CANONICAL=dict(bytes=2664217,sha256='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
LIMITS={'blocks':2560,'blocks_per_function':256,'functions':256,'image_bytes':16777216,'instructions':8192,'link_bytes':33554432,'object_bytes':1048576,'objects':64,'parameters':16,'results':3,'source_bytes':1048576,'stack_bytes':8388608,'stack_path_bytes':8384512,'stack_reserve_bytes':4096}
PARTITION_LIMITS={k:v for k,v in LIMITS.items()if k!='image_bytes'}
PARTITION_LIMITS['link_bytes']=8388608
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
ORIGINAL_NEGATIVE=['remove-publicly-reachable-body','discard-missing-original','alter-retained-body','reinsert-unreachable-body','mutate-removal-body']
ADAPTER_NEGATIVE=['remove-original-reachable-body','omit-required-retained-root','reuse-original-projection-with-missing800','alter-complete-added-body','alter-complete-inverse-added-body','reinsert-unrequested-unreachable-body']
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def receipt(r,seconds):
 need(r['started']and r['exit_code']==0 and r['stdout_EOF']and r['stderr_EOF']and r['stderr_bytes']==0 and r['timeout_seconds']==seconds and not any(r.get(k)for k in BAD),'complete original process and original timeout')
def validate_source(p):
 need(p['schema']=='heptatorch.joint3837.fill-and-reshape.complete-source.v1'and p['status']=='PASS_COMPLETE_CURRENT_PARENT_AND_FULL_SUCCESSOR_SOURCE','complete successor source outcome')
 need(p['source']==SOURCE and p['parent']==PARENT and p['functions']==3837 and p['unchanged_functions']==3834,'complete parent and successor populations')
 need(p['changed_functions']==['to_command','f64elementaryfill3132_previous_u1524_rankn_fill_admit']and p['added_functions']==['f32savedfill3836_metadata'],'exact two targets and one helper')
 need(p['whole_component_projections']and p['whole_parent_source_inverse']and p['original_all_AD_and_joint_controls_preserved']and p['all_inputs_bytes_modes_and_identity_rechecked'],'complete source inverses and original controls')
 need(p['source_checks']==dict(calls=42849,complete_call_DAG=True,complete_original_parser_and_all_function_checks=True,functions=3837,highest_ssa_slot=1504),'whole actual successor grammar/SSA/ABI/DAG')
 need(p['parent_source_checks']==dict(calls=42822,complete_call_DAG=True,complete_original_parser_and_all_function_checks=True,functions=3836,highest_ssa_slot=1504),'whole actual parent grammar/SSA/ABI/DAG')
 need(p['original_limits']==LIMITS and p['original_phase_timeout_seconds']==1200 and p['original_outer_timeout_seconds']==3600,'all original limits')
 need(p['audit']==dict(process_attempts=0,Torch_import_attempts=0)and not p['native_executed']and not p['Torch_executed']and len(p['inputs'])==702,'complete original source input population and no runtime')
def validate_preflight(p,outer,*,expected_preflight):
 need(p['schema']=='heptatorch.original800.retain-projection-preflight.v1'and p['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY','actual original complete capacity preflight')
 need(p['source']==SOURCE and p['original_projection']==ORIGINAL_PROJECTION and p['projected']==PROJECTED and p['source_lock']==PROJECTION_LOCK and p['functions']==3633,'whole projected source and adapter identities')
 need(p['original_negative_controls']==ORIGINAL_NEGATIVE and p['adapter_negative_controls']==ADAPTER_NEGATIVE,'all five original and six adapter refusals')
 need(p['complete_two_layer_inverse']and p['all_original800_in_actual_partition']and p['additional_roots']==['conv_no_grad_forward','conv_term_forward']and p['added_functions']==['conv_term_forward','conv_no_grad_forward'],'complete original800 retention and both inverses')
 cap=p['partition_capacity'];need(cap['status']=='PASS_SOURCE_ONLY'and cap['units']==len(p['units'])==31 and cap['external_call_sites']==31560 and cap['global_patch_capacity']==32768,'original31 units and32768 global call capacity')
 need(cap['external_call_sites']<=cap['global_patch_capacity']and cap['conservative_instruction_ceiling']==7000 and max(x['instructions']for x in cap['source_units'])<=7000,'original global and per-unit capacities')
 need(cap['all_complete_function_bodies_unchanged']and cap['all_original_unit_limits_preserved']and cap['original_unit_limits']==PARTITION_LIMITS and cap['complete_original_partition_source_inverse']and cap['partition_derivation']['complete_original_file_inverse'],'complete original partition and limits')
 need(p['unchanged_required_image_capacity_bytes']==16777216 and p['pure_source_audit']==dict(process_attempts=0,Torch_import_attempts=0),'original image boundary and source audit')
 need(not any(p[k]for k in ('compiler_executed','linker_executed','native_executed','Torch_executed','original35_qualified','original_F64_1124_1175_qualified','whole_pytorch_rewrite_complete')),'source-only scope')
 run=p['original_partition_execution'];need(run['exit_code']==0 and run['stderr']==pin(b'')and run['mode']=='complete_original_main_in_same_checked_process','actual entire partition execution')
 for name,want,count in [('full3836',SOURCE,3837),('original3630',ORIGINAL_PROJECTION,3631),('retained800',PROJECTED,3633)]:
  x=p['whole_source_checks'][name];need(x['source']==want and x['functions']==count and x['complete_original_parser_and_all_function_checks']and x['complete_call_DAG']and x['highest_ssa_slot']<=2047,'whole original source checks '+name)
 need(outer['schema']=='heptatorch.original800.supervised-retain-projection.v1'and outer['status']=='PASS_SUPERVISED_SOURCE_PREFLIGHT_ONLY'and outer['inner_report']==expected_preflight and outer['source_lock']==PROJECTION_LOCK and outer['original_phase_seconds']==1200,'original complete source supervisor')
 receipt(outer['terminal'],1200)
def admit(source_root,source_package,projection_package,preflight,basis,canonical,read=None,*,binding):
 source_root=Path(source_root).resolve(strict=True);source_package=Path(source_package).resolve(strict=True);projection_package=Path(projection_package).resolve(strict=True);preflight=Path(preflight).resolve(strict=True);basis=Path(basis).resolve(strict=True);canonical=Path(canonical).resolve(strict=True)
 ledger={};parent_read=read
 def R(path,want=None,mode=0o644):
  p=Path(path);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'ordinary single-link exact-mode input '+str(p))
  b=p.read_bytes()if parent_read is None else parent_read(p)
  need(type(b)is bytes and ident(s)==ident(p.lstat())and len(b)==s.st_size,'whole stable physical read '+str(p))
  if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'entire expected input '+str(p))
  row=dict(**pin(b),mode=mode,physical=ident(s));key=str(p.resolve())
  if key in ledger:need(ledger[key]==row,'same bytes/mode/identity throughout')
  ledger[key]=row;return b
 def closed(root,lock_name,want,count):
  lock=json.loads(R(root/lock_name,want));rows=lock['files'];expected={x['path']for x in rows}|{lock_name}
  need(len(expected)==count and not any(p.is_symlink()for p in root.rglob('*'))and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==expected,'complete closed source package '+str(root))
  for row in rows:R(root/row['path'],row)
  return lock
 R(HERE/'portable_binding.py',{'bytes': 12918, 'sha256': '8f6dfb0b460b7025e8d89696c912aeaba32e5cbc12c931bdc4b1b063b559d2cd'});B=load(HERE/'portable_binding.py','joint3837_portable_exact_physical_bindings');bound=B.validate(binding,R)
 need({n:binding['roots'][n]for n in ('source_root','source_package','projection_package','preflight','basis','canonical')}==dict(source_root=str(source_root),source_package=str(source_package),projection_package=str(projection_package),preflight=str(preflight),basis=str(basis),canonical=str(canonical)),'every explicit physical binding matches the admission arguments')
 SOURCE_PROOF={k:binding['reports']['source_proof'][k]for k in ('bytes','sha256')};PREFLIGHT={k:binding['reports']['preflight'][k]for k in ('bytes','sha256')};SUPERVISED_PREFLIGHT={k:binding['reports']['supervised_preflight'][k]for k in ('bytes','sha256')}
 closed(source_package,'stage-lock.json',SOURCE_LOCK,46);closed(projection_package,'source-lock.json',PROJECTION_LOCK,14)
 raw=R(source_root/'grafted/aggregate.hepta',SOURCE);proof_raw=R(source_root/'source-admission.json',SOURCE_PROOF);proof=json.loads(proof_raw);validate_source(proof)
 request_path=Path(binding['roots']['source_control'])/'request-intent.json';request_raw=R(request_path,binding['reports']['source_phase_request']);request=json.loads(request_raw)
 argv=request['argv'];need(argv[1:4]==['-I','-S','-B']and argv[0]==bound['source_python']and Path(argv[4])==source_package/'source_stage.py'and len(argv)==17,'exact actual source entry and six flag/value pairs')
 names=['--parent-source-root','--parent-build-root','--parent-source-package','--basis','--current-body-capture','--output'];need(argv[5::2]==names,'exact complete original source argument keys');args=dict(zip(argv[5::2],argv[6::2]))
 need(Path(args['--output'])==source_root and Path(args['--basis'])==basis and request['timeout_seconds']==1200 and binding['original_outer_timeout_seconds']==3600,'actual source physical roots and budgets')
 for path,want in proof['inputs'].items():
  R(Path(path),want,want['mode']);need(ledger[str(Path(path).resolve())]['physical']==want['physical'],'original complete source input identity unchanged')
 parent=R(Path(args['--parent-source-root'])/'aggregate.hepta',PARENT)
 ro=R(source_package/'reshape/before-to_command.hepta');rn=R(source_package/'reshape/to_command.hepta');fo=R(source_package/'fill/before-admit.hepta');fn=R(source_package/'fill/admit.hepta');helper=R(source_package/'fill/f32savedfill3836_metadata.hepta')
 need(parent.count(ro)==parent.count(fo)==raw.count(rn)==raw.count(fn)==1 and raw.endswith(helper),'two unique full function targets and final helper')
 need(raw[:-len(helper)].replace(fn,fo,1).replace(rn,ro,1)==parent and raw==parent.replace(ro,rn,1).replace(fo,fn,1)+helper,'entire source forward and inverse')
 fill=R(source_root/'grafted/fill3837/aggregate.hepta',proof['fill_source']);reshape=R(source_root/'grafted/reshape3836/aggregate.hepta',proof['reshape_source'])
 need(raw.replace(rn,ro,1)==fill==parent.replace(fo,fn,1)+helper and raw[:-len(helper)].replace(fn,fo,1)==reshape==parent.replace(ro,rn,1),'both whole independent child projections')
 F=lambda b:{m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',b,re.M)}
 before,after=F(parent),F(raw);need(len(before)==3836 and len(after)==3837 and set(after)-set(before)=={'f32savedfill3836_metadata'}and {n for n in before if before[n]!=after[n]}==set(proof['changed_functions']),'full function inventory and unchanged3834')
 graft=json.loads(R(source_root/'grafted/graft-report.json',proof['graft_report']));need(graft['all_function_pins']==[dict(name=n,**pin(b))for n,b in after.items()]and graft['whole_parent_source_inverse']and graft['both_component_projections_whole_equal']and graft['both_composition_orders_whole_equal'],'complete actual graft inventory and projections')
 R(source_root/'parent-admission.json',proof['parent_original_admission']);focus=json.loads(R(source_root/'focused-source-report.json',proof['focused_source']));fillfocus=json.loads(R(source_root/'fill-focused-source-report.json',proof['fill_focused_source']))
 need(focus['selector_partition']['selector_cases']==3780 and len(focus['semantic_negative_controls'])==4 and fillfocus['admit_partition']['cases']==20160 and fillfocus['metadata_partition']['cases']==2560 and len(fillfocus['negative_controls'])==7,'all original focused control populations')
 A=load(source_package/'parent-admission/admission.py','joint3837_source_original_admission_functions');parent_package=Path(args['--parent-source-package']);G,frozen=A.explicit_functions(R(parent_package/'compose.py',A.COMPOSER).decode(),parent_package,R)
 need(frozen==proof['original_source_function_pins'],'same eight complete original verifier functions')
 checkers=parent_package/'basis/metadata3815/checkers';D=load(checkers/'basis-dense-builder.py','joint3837_source_original_dense');C=load(checkers/'basis-source-checker.py','joint3837_source_original_grammar');S=load(checkers/'basis-ssa-slot-checker.py','joint3837_source_original_ssa')
 need(D.LIMITS==PARTITION_LIMITS,'complete original parser limits separate from native linker wrapper limits')
 need(G.checked_math(raw,D,C,S)==proof['source_checks']and G.checked_math(parent,D,C,S)==proof['parent_source_checks'],'actual entire source grammar/SSA/ABI/DAG reexecution')
 p_raw=R(preflight,PREFLIGHT);p=json.loads(p_raw);outer_raw=R(preflight.parent.parent/'report.json',SUPERVISED_PREFLIGHT);outer=json.loads(outer_raw);validate_preflight(p,outer,expected_preflight=PREFLIGHT)
 prep=preflight.parent.parent.parent;preparer_package=Path(binding['roots']['preparer_package']);closed(preparer_package,'source-lock.json',PREPARER_LOCK,8)
 status_raw=R(prep/'old-admit-status-proof.json',STATUS_PROOF);status=json.loads(status_raw);B=load(preparer_package/'old_admit_readonly.py','joint3837_complete_old_admit_status_proof')
 need(B.prove(raw)==status,'full204 closure status proof and seven controls reexecuted')
 projection_root=preflight.parent/'projection';projected=R(projection_root/'aggregate.hepta',PROJECTED);original_projection=R(projection_root/'original-project/aggregate.hepta',ORIGINAL_PROJECTION)
 projection_report=json.loads(R(projection_root/'report.json',p['projection_report']));R(projection_root/'inverse.json',p['inverse'])
 for name,data in [('full3836',raw),('original3630',original_projection),('retained800',projected)]:
  need(dict(source=pin(data),**G.checked_math(data,D,C,S))==p['whole_source_checks'][name],'complete actual projected grammar '+name)
 partition_root=preflight.parent/'partition';manifest_raw=R(partition_root/'manifest.json',p['actual_partition_manifest']);manifest=json.loads(manifest_raw);partition=json.loads(R(partition_root/'partition.json',p['actual_partition_report']))
 need(R(partition_root/'runtime.hepta')==projected and partition['partition_capacity']==p['partition_capacity']and len(manifest['units'])==31,'actual selected partition source and complete capacity report')
 names=set()
 for item,want in zip(manifest['units'],p['units']):
  need(item['name']==want['name'],'all units in exact order');unit_raw=R(partition_root/item['path'],want['source']);unit=D.parse_source(unit_raw,unit=True)
  for name,body in unit['definitions'].items():C.check_function(name,body)
  slots=S.inspect_source(unit_raw,D,unit=True);highest=max(x['highest_ssa_slot']for x in slots)
  need(dict(name=item['name'],source=pin(unit_raw),highest_ssa_slot=highest,functions=unit['functions'],signatures=len(unit['signatures']),blocks=unit['blocks'],instructions=unit['instructions'])==want and highest<=2047,'whole actual unit source/checks')
  names.update(unit['definitions'])
 canonical_raw=R(canonical,CANONICAL);original800=D.parse_source(canonical_raw)['definitions'];need(len(original800)==800 and set(original800)<=names,'all original800 physically in actual31 units')
 for path,want in p['unchanged_original_inputs'].items():R(Path(path),want)
 need(R(preflight.parent/'partition.stdout',p['original_partition_execution']['stdout'])is not None and R(preflight.parent/'partition.stderr',p['original_partition_execution']['stderr'])==b'','complete original planner streams')
 for path,row in list(ledger.items()):R(Path(path),row,row['mode'])
 return dict(schema='heptatorch.joint3837.complete-source-capacity-physical-readback.v1',status='PASS_FULL_SOURCE_CAPACITY_AND_PHYSICAL_INPUTS_ONLY',source=SOURCE,projected=PROJECTED,source_proof=SOURCE_PROOF,preflight=PREFLIGHT,supervised_preflight=SUPERVISED_PREFLIGHT,old_admit_status_proof=STATUS_PROOF,source_package=SOURCE_LOCK,projection_package=PROJECTION_LOCK,complete_source_phase_request=request,portable_binding=binding,portable_binding_validation=bound,whole_component_and_parent_inverses=True,whole_source_checks_reexecuted=True,old_admit_status_proof_reexecuted=True,all_original800_in_actual_partition=True,functions=3837,projected_functions=3633,units=31,external_call_sites=31560,global_call_capacity=32768,original_limits=LIMITS,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,physical_inputs=ledger,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('source-root','source-package','projection-package','preflight','basis','canonical','binding','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated interpreter');r=admit(a.source_root,a.source_package,a.projection_package,a.preflight,a.basis,a.canonical,binding=json.loads(a.binding.read_bytes()))
 with a.output.open('x')as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:r[k]for k in ('status','source','projected','units','external_call_sites')},sort_keys=True))
if __name__=='__main__':main()
