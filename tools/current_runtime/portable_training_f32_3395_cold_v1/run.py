#!/usr/bin/env python3
"""Build two fresh native images from the completely admitted3395 source."""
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
 result=dict(schema='heptatorch.training-joint3395.paired-cold.v1',status='FAIL_COMPLETE_PAIRED_BUILD_RETAINED',native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 try:
  builder_lock_path=Path(__file__).resolve().with_name('builder-lock.json');builder_lock_raw=read(builder_lock_path)
  need(pin(builder_lock_raw)==dict(bytes=2236,sha256='d1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7'),'entire frozen dense-builder contract')
  fixed=json.loads(builder_lock_raw)
  need(all(C[key]==fixed[key] for key in ('builder_pins','tool_pins')),'exact original native tool bytes and all8 builder file identities')
  need(all(isinstance(C[key],str) and Path(C[key]).is_absolute() for key in ('builder','compiler','linker','supervisor')),'explicit absolute relocation of the same frozen build inputs')
  inputs[str(builder_lock_path)]=pin(builder_lock_raw)
  source_path=Path(C['source']);proof_path=Path(C['source_report']);source=read(source_path);proof_raw=read(proof_path)
  need(pin(source)==C['source_pin'] and pin(proof_raw)==C['source_report_pin'],'complete admitted source and proof')
  proof=json.loads(proof_raw)
  need(proof['status']=='PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY' and proof['functions']==3395 and proof['source']==pin(source) and proof['all_complete_inputs_unchanged'],'complete3395 source admission')
  need(proof['graft']['joint_parent_complete_inverse'] and proof['graft']['training_parent_complete_ordered_projection'],'both entire original parent projections')
  inputs[str(source_path)]=pin(source);inputs[str(proof_path)]=pin(proof_raw)
  portable_path=Path(C['portable_source_report']);portable_raw=read(portable_path);portable=json.loads(portable_raw)
  need(pin(portable_raw)==C['portable_source_report_pin'],'entire actual portable source admission')
  need(portable['status']=='PASS_COMPLETE_CHECKOUT_SOURCE' and portable['functions']==3395
       and portable['source']==pin(source) and portable['actual3395_source_admission']==pin(proof_raw)
       and portable['source_inputs']==825 and portable['all_original759_inputs_unchanged']
       and portable['source_from_complete_checkout_only'] and not portable['historical_aggregate_input_paths_used']
       and portable['all_original3395_source_checks_preserved'] and portable['whole_original_join_inverse']
       and portable['all3395_function_SSA_checked'] and portable['complete_call_arities_and_DAG_checked']
       and portable['all_inputs_unchanged'],'complete actual checkout-only 3395 source')
  source_lock_path=Path(C['source_repository'])/'tools/current_runtime/portable_training_f32_3395_v1/inputs-lock.json'
  source_lock_raw=read(source_lock_path);source_lock=json.loads(source_lock_raw)
  need(pin(source_lock_raw)==portable['inputs_lock']==C['portable_inputs_lock_pin'] and len(source_lock['files'])==825
       and source_lock['all_original759_preserved'],'entire original825 checkout source input lock')
  inputs[str(portable_path)]=pin(portable_raw);inputs[str(source_lock_path)]=pin(source_lock_raw)
  for rel,want in source_lock['files'].items():
   name=Path(rel);need(not name.is_absolute() and '..' not in name.parts,'contained complete checkout input')
   local=Path(C['source_repository'])/name;need(pin(read(local))==want,'entire portable checkout dependency '+rel);inputs[str(local)]=want
  labels=['complete-checkout3335','original-f32-nonleaf3348','original-f32-integer-tanh3351','whole-original3395-join']
  need([p['phase'] for p in portable['processes']]==labels,'all four actual source execution phases')
  for p in portable['processes']:
   t=p['terminal'];logs=portable_path.parent/'processes'/p['phase']
   terminal_raw=read(logs/'terminal.json')
   need(json.loads(terminal_raw)==t,'entire actual original source terminal')
   inputs[str(logs/'terminal.json')]=pin(terminal_raw)
   need(t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0
        and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'original source process predicate')
   for ch in ('stdout','stderr'):
    stream=logs/('runner.'+ch);wanted=dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
    need(pin(read(stream))==wanted,'complete original source process stream');inputs[str(stream)]=wanted
  need(len(C['source_producer_inputs'])==21,'entire21-input source admission population')
  for relative,want in C['source_producer_inputs'].items():
   rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete source-producer path')
   p=Path(C['source_repository'])/rel;need(pin(read(p))==want,'all21 original source admission inputs '+relative);inputs[str(p)]=want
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
  phase('partition',part/'partition_portable.py',['--runtime',composed/'aggregate.hepta','--rng',part/'rng03.hepta','--owners',part/'owners.hepta','--name','training-joint3395-v1','--prefix','joint3395','--output',units])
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
  need(builds['native-first']['native']==C['expected_native'],'exact independently observed3395 native image reproduced')
  for name,expected in zip(('native-first','native-second'),pair):
   need(inventory(R/name)==expected,'entire cold products re-read after both builds '+name)
   need(pin(read(R/name/'build.json'))==builds[name]['build'],'entire original build report re-read after both builds '+name)
  need(inventory(units)==part_inputs,'entire partition remains unchanged')
  need(all(pin(read(p))==want for p,want in inputs.items()),'every complete original source, builder and tool input unchanged')
  result.update(portable_source_report=pin(portable_raw),complete825_checkout_source_inputs_checked=True,all_original759_source_inputs_preserved=True,all_four_actual_source_processes_and_streams_checked=True,explicit_same_byte_path_relocations={key:dict(original=fixed[key],current=C[key]) for key in ('builder','compiler','linker','supervisor')})
  result.update(status='PASS_COMPLETE_PAIRED_COLD_BUILD',functions=3395,source=pin(source),native=builds['native-first']['native'],builds=builds,complete_products_identical=True,complete_products_and_reports_reread_after_both_builds=True,complete_frozen_builder_copies=True,product_count=len(pair[0]),all_inputs_unchanged=True,source_report=pin(proof_raw),partition=pin(read(units/'partition.json')),partition_units=unit_count,inputs=inputs,builder_pins=C['builder_pins'],parent_producers_regenerated_here=False,previous_numerical_qualification_transferred=False)
 except BaseException:result['error']=traceback.format_exc()
 result['processes']=phases;save(R/'report.json',result)
 print(json.dumps({k:result.get(k) for k in ('status','functions','source','native','partition_units','error')}),flush=True)
 return int(result['status']!='PASS_COMPLETE_PAIRED_COLD_BUILD')
if __name__=='__main__':raise SystemExit(main())
