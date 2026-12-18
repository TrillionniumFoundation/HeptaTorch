#!/usr/bin/env python3
"""Build two fresh native images from the completely admitted I64 argument successor."""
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
def validate_controller():
 here=Path(__file__).resolve().parent;bound={}
 for derived_name,original_name,journal_name in (
  ("basis-FMA-run.py","basis-joint3395-run.py","basis-FMA-controller-inverse.json"),
  ("run.py","basis-FMA-run.py","controller-inverse.json")):
  derived=read(here/derived_name);original=read(here/original_name);journal_raw=read(here/journal_name);journal=json.loads(journal_raw)
  need(pin(derived)==journal["derived"] and pin(original)==journal["original"],"entire actual cold driver identities")
  recovered=derived.decode()
  for e in reversed(journal["edits"]):
   need(recovered.count(e["after"])==e["count"],"unique complete driver inverse edit")
   recovered=recovered.replace(e["after"],e["before"])
  need(recovered.encode()==original,"whole original cold driver recovered")
  replay=original.decode()
  for e in journal["edits"]:
   need(replay.count(e["before"])==e["count"],"unique complete driver forward edit")
   replay=replay.replace(e["before"],e["after"])
  need(replay.encode()==derived,"whole actual cold driver forward roundtrip")
  for name,raw in ((derived_name,derived),(original_name,original),(journal_name,journal_raw)):bound[str(here/name)]=pin(raw)
 return bound
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--config',type=Path,required=True);a=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked cold build')
 config_raw=read(a.config);C=json.loads(config_raw);R=Path(C['output']);os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
 inputs={str(a.config):pin(config_raw),str(Path(__file__).resolve()):pin(read(__file__))};phases=[]
 inputs.update(validate_controller())
 result=dict(schema='heptatorch.training-fma3395-int64-argument.paired-cold.v1',status='FAIL_COMPLETE_PAIRED_BUILD_RETAINED',native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 try:
  builder_lock_path=Path(__file__).resolve().with_name('builder-lock.json');builder_lock_raw=read(builder_lock_path)
  need(pin(builder_lock_raw)==dict(bytes=2236,sha256='d1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7'),'entire frozen dense-builder contract')
  fixed=json.loads(builder_lock_raw)
  need(all(C[key]==fixed[key] for key in ('builder','builder_pins','compiler','linker','tool_pins','supervisor')),'exact fixed native tools, original supervisor and all8 builder files')
  inputs[str(builder_lock_path)]=pin(builder_lock_raw)
  source_path=Path(C['source']);proof_path=Path(C['source_report']);source=read(source_path);proof_raw=read(proof_path)
  need(pin(source)==C['source_pin'] and pin(proof_raw)==C['source_report_pin'],'complete admitted source and proof')
  proof=json.loads(proof_raw)
  need(proof['status']=='PASS_COMPLETE_TRAINING_FMA3395_INT64_ARGUMENT_SOURCE_ONLY' and proof['functions']==3395 and proof['source']==pin(source) and proof['all_complete_inputs_unchanged'] and proof['all3395_function_SSA_checked'],'entire actual I64 source admission')
  need(proof['strict_parser']['functions']==3395 and proof['actual_source_highest_SSA_slot']<=2047 and proof['original_native_highest_SSA_slot_limit']==2047,'whole strict parser and unchanged native SSA limit')
  need(proof['graft']['status']=='PASS_COMPLETE_PARENT_AND_TARGET_INVERSE' and proof['graft']['functions']==3395 and proof['graft']['unchanged_function_bodies']==3394 and proof['graft']['entire_parent_recovered'] and proof['graft']['original_region_inverse'],'entire one-function target inverse')
  need(len(proof['whole_function_provenance'])==3395 and [r['function'] for r in proof['whole_function_provenance'] if r['changed']]==['ranknmm_restore_v1_previous_argument'],'all3395 complete source provenance entries')
  need(len(proof['whole_kernel_helper_proof']['whole_helper_definitions'])==7 and len(proof['complete_kernel_admission']['kernel_admission_closure'])==170 and proof['complete_kernel_admission']['kernel_prelude_putw_callers']==['terror'],'all seven original helpers and complete170 kernel admission')
  need(tuple(proof['complete_boundary'][k] for k in ('cases','leaves','unfinished_branches','discarded_branches'))==(14,22,0,0),'complete original boundary domain with no discarded branch')
  need(len(proof['behavior_controls'])==6 and all(x['status']=='PASS_EXPECTED_BEHAVIOR_REJECTION' for x in proof['behavior_controls']) and len(proof['static_corruption_controls'])==3 and all(x['status']=='PASS_EXPECTED_REJECTION' for x in proof['static_corruption_controls']),'all six behavior and three static source corruption controls')
  need(proof['audit']==dict(process_attempts=0,network_attempts=0) and not any(proof[k] for k in ('native_built','native_executed','Torch_executed','numerical_qualification_transferred','runtime_qualified')),'original source proof scope')
  parent_source=read(proof['parent_source_path']);parent_raw=read(proof['parent_source_report_path']);parent=json.loads(parent_raw)
  need(pin(parent_source)==proof['parent']==proof['graft']['parent'] and pin(parent_raw)==proof['parent_source_admission'] and parent==proof['parent_report'],'complete actual parent source and original raw source report')
  inputs[proof['parent_source_path']]=pin(parent_source);inputs[proof['parent_source_report_path']]=pin(parent_raw)
  need(parent['status']=='PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY' and parent['functions']==3395 and parent['source']==pin(parent_source) and parent['all_complete_inputs_unchanged'],'complete3395 source admission')
  need(parent['graft']['whole_parent_inverse'] and parent['graft']['all3394_other_functions_unchanged'] and parent['graft']['whole_original_vjp_inverse'] and parent['graft']['sigmoid_block_unchanged'] and parent['graft']['outer_gradient_multiply_unchanged'] and parent['complete_existing_fmaf_closure'] and len(parent['corruption_controls'])==8 and all(x['status']=='PASS_EXPECTED_REJECTION' for x in parent['corruption_controls']),'whole original parent, scalar closure and all real source controls')
  need(proof['parent_producer_reexecuted'] and proof['parent_reexecution']['status']==parent['status'] and proof['parent_reexecution']['source']==pin(parent_source) and proof['parent_reexecution']['all_complete_inputs_unchanged'] and proof['parent_reexecution']['all3395_function_SSA_checked'],'entire physical parent producer was reexecuted')
  inputs[str(source_path)]=pin(source);inputs[str(proof_path)]=pin(proof_raw)
  need(len(C['source_producer_inputs'])==14,'entire14-input source admission population')
  for relative,want in C['source_producer_inputs'].items():
   rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete source-producer path')
   p=Path(C['source_repository'])/rel;need(pin(read(p))==want,'all14 complete successor source admission inputs '+relative);inputs[str(p)]=want
  graft_path=Path(C['source_repository'])/'tools/current_runtime/training_fma3395_int64_argument_v1/graft.py'
  spec=importlib.util.spec_from_file_location('i64_complete_source_graft',graft_path);G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
  need(G.validate(parent_source,source)==proof['graft'],'complete actual source/parent whole-function inverse reexecuted')
  actual_functions=G.functions(source)
  review_path=graft_path.with_name('kernel-review.json');review_raw=read(review_path);review=json.loads(review_raw)
  need(review['rows']==proof['complete_kernel_admission']['kernel_admission_closure'] and len(review['rows'])==170,'all170 original complete kernel admission rows')
  need(all(pin(actual_functions[r['name']])==r['pin'] for r in review['rows']),'every current complete kernel admission body matches the fixed original')
  inputs[str(review_path)]=pin(review_raw)
  for collection in ('inputs','parents'):
   for p,want in proof[collection].items():need(pin(read(p))==want,'complete producer or parent '+p);inputs[p]=want
  sup=Path(C['supervisor']);need(pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original process supervisor');inputs[str(sup)]=pin(read(sup))
  spec=importlib.util.spec_from_file_location('joint3395_original_process',sup);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
  for name in ('compiler','linker'):
   need(pin(read(C[name]))==C['tool_pins'][name],'whole native tool '+name);inputs[C[name]]=C['tool_pins'][name]
  builder=R/'builder'
  for relative,want in C['builder_pins'].items():
   rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete builder path')
   original=Path(C['builder'])/rel;raw=read(original);need(pin(raw)==want,'whole frozen dense builder '+relative);inputs[str(original)]=want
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
  phase('partition',part/'partition_portable.py',['--runtime',composed/'aggregate.hepta','--rng',part/'rng03.hepta','--owners',part/'owners.hepta','--name','training-fma3395-int64-argument-v1','--prefix','int64arg3395','--output',units])
  partition=json.loads(read(units/'partition.json'));need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==pin(source)['sha256'],'complete source partition')
  unit_count=partition['units_planned'];need(0<unit_count<=64,'original64-object capacity');part_inputs=inventory(units)
  pair=[];builds={}
  for name in ('native-first','native-second'):
   d=R/name
   phase(name,builder/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',units/'manifest.json','--source-root',units,'--compiler',C['compiler'],'--linker',C['linker'],'--output',d])
   braw=read(d/'build.json');n=json.loads(braw);native=pin(read(d/'heptatorch'))
   need(n['status']=='PASS_NATIVE_BUILD_ONLY' and n['functions']==3395 and n['source_sha256']==pin(source)['sha256'] and n['native_sha256']==native['sha256'] and not n['objects_reused'] and n['all_inputs_unchanged'],'complete fresh native build '+name)
   need(n['compiler_sha256']==C['tool_pins']['compiler']['sha256'] and n['linker_sha256']==C['tool_pins']['linker']['sha256'] and len(n['processes'])==n['units_planned']+1,'every native compiler and linker process')
   need(n['units_planned']==unit_count and n['limits']['image_bytes']==16777216 and n['limits']['objects']==64 and n['limits']['instructions']==8192 and n['limits']['functions']==256,'all original native limits retained')
   need(n['linker_image16_derivation']['complete_original_source_inverse'] and n['linker_image16_derivation']['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e','whole original native linker inverse')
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
  result.update(status='PASS_COMPLETE_PAIRED_COLD_BUILD',functions=3395,source=pin(source),native=builds['native-first']['native'],builds=builds,complete_products_identical=True,complete_products_and_reports_reread_after_both_builds=True,complete_frozen_builder_copies=True,product_count=len(pair[0]),all_inputs_unchanged=True,source_report=pin(proof_raw),partition=pin(read(units/'partition.json')),partition_units=unit_count,inputs=inputs,builder_pins=C['builder_pins'],parent_producers_regenerated_here=False,previous_numerical_qualification_transferred=False)
 except BaseException:result['error']=traceback.format_exc()
 result['processes']=phases;save(R/'report.json',result)
 print(json.dumps({k:result.get(k) for k in ('status','functions','source','native','partition_units','error')}),flush=True)
 return int(result['status']!='PASS_COMPLETE_PAIRED_COLD_BUILD')
if __name__=='__main__':raise SystemExit(main())
