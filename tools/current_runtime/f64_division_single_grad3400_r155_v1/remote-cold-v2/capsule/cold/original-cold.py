#!/usr/bin/env python3
"""Build two fresh native images from the fully inverted combined3397 source."""
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
def need(v,message):
 if not v:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'complete ordinary file '+str(p))
 raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete file '+str(p));return raw
def save(path,value):
 with Path(path).open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def inventory(directory):
 need(stat.S_ISDIR(directory.lstat().st_mode) and not directory.is_symlink(),'ordinary product directory')
 result={}
 for p in sorted(directory.rglob('*')):
  a=p.lstat();need(not p.is_symlink(),'no linked product')
  if stat.S_ISDIR(a.st_mode):continue
  need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'only ordinary single-link products')
  raw=read(p);b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete product inventory')
  if p!=directory/'build.json':result[p.relative_to(directory).as_posix()]=dict(mode=stat.S_IMODE(a.st_mode),**pin(raw))
 return result
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--config',type=Path,required=True);a=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked cold build')
 config_raw=read(a.config);C=json.loads(config_raw);R=Path(C['output']);os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
 inputs={str(a.config):pin(config_raw),str(Path(__file__).resolve()):pin(read(__file__))};phases=[]
 result=dict(schema='heptatorch.combined-training-owner3397.paired-cold.r148.v1',status='FAIL_COMPLETE_PAIRED_BUILD_RETAINED',native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 try:
  builder_lock_path=Path(__file__).resolve().with_name('builder-lock.json');builder_lock_raw=read(builder_lock_path)
  need(pin(builder_lock_raw)==dict(bytes=2242,sha256='285f44fcd1ad0eb53e82215a45d916196203dc956df551df1cdbe7f3e8e67101'),'entire frozen dense-builder contract')
  fixed=json.loads(builder_lock_raw)
  need(all(C[key]==fixed[key] for key in ('builder','builder_pins','compiler','linker','tool_pins','supervisor')),'exact fixed native tools, original supervisor and all8 builder files')
  inputs[str(builder_lock_path)]=pin(builder_lock_raw)
  inverse_path=builder_lock_path.with_name('builder-owner-inverse.json');inverse_raw=read(inverse_path)
  need(pin(inverse_raw)==dict(bytes=89571,sha256='b0a66dedb6256e6c206639150cdeaf2f1297bbab5948256ac9221a7fdfaa5fe1'),'whole original Owner builder inverse capsule')
  owner_inverse=json.loads(inverse_raw);owner_builder_rows={row['path']:row for row in owner_inverse['files']}
  need(len(owner_builder_rows)==3 and owner_inverse['all_original_predicates_unchanged'] and owner_inverse['semantic_checks_removed']==0,'all three original builder byte inverses')
  inputs[str(inverse_path)]=pin(inverse_raw)
  source_path=Path(C['source']);proof_path=Path(C['source_report']);source=read(source_path);proof_raw=read(proof_path)
  need(pin(source)==C['source_pin'] and pin(proof_raw)==C['source_report_pin'],'complete admitted source and proof')
  proof=json.loads(proof_raw)
  need(proof['status']=='PASS_COMPLETE_COMBINED_TRAINING_OWNER3397_SOURCE_ONLY' and proof['functions']==3397 and proof['source']==pin(source) and proof['all_complete_inputs_unchanged'],'complete3397 source admission')
  need(all(proof[key] for key in ('complete_immediate_and_ancestor_inverses','whole_qualified3353_inverse','whole_training3395_inverse','whole_training_fma3395_inverse','original_complete_call_ABI_DAG_routes_readonly_gates_executed','all3397_function_SSA_checked')) and proof['original_semantic_checks_removed']==0,'all complete original source gates and parent inverses')
  need(proof['actual_source_highest_SSA_slot']==1504 and proof['original_native_highest_SSA_slot_limit']==2047 and proof['owner']==C['builder_pins']['tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta'],'unchanged native SSA limit and exact selected Owner')
  need(not any(proof[key] for key in ('native_built','native_executed','Torch_executed','numerical_qualification_transferred','default_runtime_promoted','full_pytorch_rewrite_complete')),'source-only qualification scope')
  inputs[str(source_path)]=pin(source);inputs[str(proof_path)]=pin(proof_raw)
  need(len(C['source_producer_inputs'])==27,'entire27-input source admission population')
  for relative,want in C['source_producer_inputs'].items():
   rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete source-producer path')
   p=Path(C['source_repository'])/rel;need(pin(read(p))==want,'all27 complete successor source admission inputs '+relative);inputs[str(p)]=want
  need(len(proof['inputs'])==106,'all106 complete original producer and parent inputs')
  for p,want in proof['inputs'].items():need(pin(read(p))==want,'complete producer or parent '+p);inputs[p]=want
  need(set(C['source_parents'])=={'baseline3335','qualified3353','training3395','training_fma3395'},'complete four-parent source population')
  for label,specification in C['source_parents'].items():
   p=specification['path'];want=specification['pin'];need(pin(read(p))==want and proof['inputs'][p]==want,'whole explicit parent '+label);inputs[p]=want
  artifacts={}
  need(set(C['source_artifacts'])=={'whole-parent-inverses.json','source-gates.json','function-provenance.json'},'complete source proof artifact population')
  for label,specification in C['source_artifacts'].items():
   p=specification['path'];data=read(p);want=specification['pin'];need(pin(data)==want and proof[label[:-5].replace('-','_')]==want,'whole complete source proof '+label);inputs[p]=want;artifacts[label]=json.loads(data)
  inverse=artifacts['whole-parent-inverses.json'];gates=artifacts['source-gates.json'];provenance=artifacts['function-provenance.json']
  need(inverse['source']==pin(source) and inverse['functions']==3397 and inverse['qualified3353']['whole_parent_inverse'] and inverse['pre_double3353']['whole_parent_inverse'],'whole qualified parent and pre-double inverses')
  need(set(inverse['immediate_parent_projections'])=={'baseline3335','training3395','training_fma3395'} and all(row['whole_parent_inverse'] for row in inverse['immediate_parent_projections'].values()),'every immediate ordered parent inverse')
  need(set(inverse['complete_ancestor_projections'])=={'common3227','training3271','common3324','training3368','private3335','f323348','math3351'} and all(row['whole_parent_inverse'] for row in inverse['complete_ancestor_projections'].values()),'every original ancestor inverse')
  need(inverse['all_original_training_inverse_predicates_preserved'] and inverse['all_original_parent_reports_unchanged'] and inverse['semantic_checks_removed']==0,'original semantic and inverse predicates retained')
  need(inverse['fma_effective_operand_equivalence']['whole_variant_substitution_checked'] and inverse['fma_effective_operand_equivalence']['all_scalar_dependency_bodies_unchanged'],'whole selected FMA variant equivalence')
  need(gates['original_SSA_functions_checked']==3397 and gates['highest_SSA_slot']==1504 and gates['original_limit']==2047 and gates['strict_parser']['functions']==3397 and gates['current_merged_owner_reader_closure_exact'],'whole final SSA, strict parser and original Owner reader closure')
  need(set(gates['original_complete_call_ABI_and_DAG'])==set(gates['original_structural_gates'])=={'qualified3353','training3395','training_fma3395'} and all(row['entire_native_call_graph_acyclic'] for row in gates['original_structural_gates'].values()),'all three original ABI, DAG and structural gates')
  need(len(gates['readonly_selection_closures'])==9 and len(gates['complete_existing_scalar_closure'])==6 and provenance['source']==pin(source) and len(provenance['functions'])==3397,'all original readonly and scalar closures and whole function provenance')
  original_spec=C['original_fma_report'];original_raw=read(original_spec['path']);need(pin(original_raw)==original_spec['pin']==inverse['original_fma_source_admission'],'complete unchanged original FMA parent admission');original=json.loads(original_raw);inputs[original_spec['path']]=pin(original_raw)
  need(original['status']=='PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY' and original['functions']==3395 and original['source']==C['source_parents']['training_fma3395']['pin'] and original['all_complete_inputs_unchanged'],'original3395 source admission retained')
  need(original['graft']['whole_parent_inverse'] and original['graft']['all3394_other_functions_unchanged'] and original['graft']['whole_original_vjp_inverse'] and original['graft']['sigmoid_block_unchanged'] and original['graft']['outer_gradient_multiply_unchanged'] and original['complete_existing_fmaf_closure'] and len(original['corruption_controls'])==8 and all(x['status']=='PASS_EXPECTED_REJECTION' for x in original['corruption_controls']),'whole original parent, scalar closure and all real source controls')
  for collection in ('inputs','parents'):
   for p,want in original[collection].items():need(pin(read(p))==want,'unchanged complete original FMA producer or parent '+p);inputs[p]=want
  sup=Path(C['supervisor']);need(pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original process supervisor');inputs[str(sup)]=pin(read(sup))
  spec=importlib.util.spec_from_file_location('combined3397_original_process',sup);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
  for name in ('compiler','linker'):
   need(pin(read(C[name]))==C['tool_pins'][name],'whole native tool '+name);inputs[C[name]]=C['tool_pins'][name]
  builder=R/'builder'
  for relative,want in C['builder_pins'].items():
   rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete builder path')
   original=Path(C['builder'])/rel;raw=read(original);need(pin(raw)==want,'whole frozen dense builder '+relative);inputs[str(original)]=want
   if relative in owner_builder_rows:
    row=owner_builder_rows[relative];old=row['whole_original'].encode();new=row['whole_successor'].encode()
    need(raw==new and pin(old)==row['original'] and pin(new)==row['successor']==want and row['count']==1,'whole old and selected builder bodies '+relative)
    before=row['before'].encode();after=row['after'].encode()
    need(old.count(before)==new.count(after)==1 and old.replace(before,after,1)==new and new.replace(after,before,1)==old and row['complete_original_source_inverse'],'exact original builder Owner binding inverse '+relative)
   target=builder/rel;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb') as f:f.write(raw)
   target.chmod(0o644);inputs[str(target)]=want
  composed=R/'composed';composed.mkdir()
  with (composed/'aggregate.hepta').open('xb') as f:f.write(source)
  with (composed/'source-admission.json').open('xb') as f:f.write(proof_raw)
  inputs[str(composed/'aggregate.hepta')]=pin(source);inputs[str(composed/'source-admission.json')]=pin(proof_raw)
  save(R/'inputs.json',inputs)
  def phase(name,script,args,timeout=2400):
   logs=R/'processes'/name;logs.mkdir(parents=True,exist_ok=False);argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
   save(logs/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=timeout))
   t=P.execute(argv,logs,timeout,cwd=R,mirror_stderr=True);save(logs/'terminal.json',t);phases.append(dict(phase=name,terminal=t))
   for ch in ('stdout','stderr'):need(pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256']),'full original process stream '+ch)
   need(t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'original complete process predicate '+name)
   print(json.dumps(dict(phase=name,status='PASS',seconds=t['elapsed_seconds'])),flush=True)
  part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';units=R/'partition'
  phase('partition',part/'partition_portable.py',['--runtime',composed/'aggregate.hepta','--rng',part/'rng03.hepta','--owners',part/'owners.hepta','--name','combined-training-owner3397-r148-v1','--prefix','joint3397','--output',units])
  partition=json.loads(read(units/'partition.json'));need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==pin(source)['sha256'],'complete source partition')
  unit_count=partition['units_planned'];need(0<unit_count<=64,'original64-object capacity');part_inputs=inventory(units)
  pair=[];builds={}
  for name in ('native-first','native-second'):
   d=R/name
   phase(name,builder/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',units/'manifest.json','--source-root',units,'--compiler',C['compiler'],'--linker',C['linker'],'--output',d])
   braw=read(d/'build.json');n=json.loads(braw);native=pin(read(d/'heptatorch'))
   need(n['status']=='PASS_NATIVE_BUILD_ONLY' and n['functions']==3397 and n['source_sha256']==pin(source)['sha256'] and n['native_sha256']==native['sha256'] and not n['objects_reused'] and n['all_inputs_unchanged'],'complete fresh native build '+name)
   need(n['compiler_sha256']==C['tool_pins']['compiler']['sha256'] and n['linker_sha256']==C['tool_pins']['linker']['sha256'] and len(n['processes'])==n['units_planned']+1,'every native compiler and linker process')
   need(n['units_planned']==unit_count and n['limits']['image_bytes']==16777216 and n['limits']['objects']==64 and n['limits']['instructions']==8192 and n['limits']['functions']==256,'all original native limits retained')
   need(n['linker_image16_derivation']['complete_original_source_inverse'] and n['linker_image16_derivation']['original_sha256']==C['builder_pins']['tools/current_runtime/linker_input32_v1/portable.py']['sha256'] and owner_builder_rows['tools/current_runtime/linker_input32_v1/portable.py']['original']['sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e','whole original native linker inverse')
   need(n['units'][-1]['name']=='owners' and n['units'][-1]['source_sha256']==C['builder_pins']['tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta']['sha256'],'complete diagnostic-preserving Owner source')
   products=inventory(d);required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
   for unit in n['units']:required.update(unit['name']+suffix for suffix in ('.hepta','.o','.stderr'))
   need(set(products)==required,'entire original cold product population')
   save(R/(name+'-products.json'),products);pair.append(products)
   builds[name]=dict(native=native,build=pin(braw),units=unit_count,processes=len(n['processes']),products=pin(read(R/(name+'-products.json'))),product_count=len(products),source=pin(source),stack=n['stack'])
  need(len(pair)==2 and pair[0]==pair[1],'every complete cold product byte and mode identical')
  for name,expected in zip(('native-first','native-second'),pair):
   need(inventory(R/name)==expected,'entire cold products re-read after both builds '+name)
   need(pin(read(R/name/'build.json'))==builds[name]['build'],'entire original build report re-read after both builds '+name)
  need(inventory(units)==part_inputs,'entire partition remains unchanged')
  need(all(pin(read(p))==want for p,want in inputs.items()),'every complete original source, builder and tool input unchanged')
  result.update(status='PASS_COMPLETE_PAIRED_COLD_BUILD',functions=3397,source=pin(source),native=builds['native-first']['native'],builds=builds,complete_products_identical=True,complete_products_and_reports_reread_after_both_builds=True,complete_frozen_builder_copies=True,product_count=len(pair[0]),all_inputs_unchanged=True,source_report=pin(proof_raw),partition=pin(read(units/'partition.json')),partition_units=unit_count,inputs=inputs,builder_pins=C['builder_pins'],parent_producers_regenerated_here=False,previous_numerical_qualification_transferred=False)
 except BaseException:result['error']=traceback.format_exc()
 result['processes']=phases;save(R/'report.json',result)
 print(json.dumps({k:result.get(k) for k in ('status','functions','source','native','partition_units','error')}),flush=True)
 return int(result['status']!='PASS_COMPLETE_PAIRED_COLD_BUILD')
if __name__=='__main__':raise SystemExit(main())
