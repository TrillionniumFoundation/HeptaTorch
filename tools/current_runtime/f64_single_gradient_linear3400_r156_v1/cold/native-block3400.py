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
phase('partition',part/'partition_portable.py',['--runtime',composed/'aggregate.hepta','--rng',part/'rng03.hepta','--owners',part/'owners.hepta','--name','f64-linear-single-grad3400-r156-v1','--prefix','f64singlelinearunit3400','--output',units])
partition=json.loads(read(units/'partition.json'));need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==pin(source)['sha256'],'complete source partition')
unit_count=partition['units_planned'];need(0<unit_count<=64,'original64-object capacity');part_inputs=inventory(units)
pair=[];builds={}
for name in ('native-first','native-second'):
 d=R/name
 phase(name,builder/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',units/'manifest.json','--source-root',units,'--compiler',C['compiler'],'--linker',C['linker'],'--output',d])
 braw=read(d/'build.json');n=json.loads(braw);native=pin(read(d/'heptatorch'))
 need(n['status']=='PASS_NATIVE_BUILD_ONLY' and n['functions']==3400 and n['source_sha256']==pin(source)['sha256'] and n['native_sha256']==native['sha256'] and not n['objects_reused'] and n['all_inputs_unchanged'],'complete fresh native build '+name)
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
result.update(status='PASS_COMPLETE_PAIRED_COLD_BUILD',functions=3400,source=pin(source),native=builds['native-first']['native'],builds=builds,complete_products_identical=True,complete_products_and_reports_reread_after_both_builds=True,complete_frozen_builder_copies=True,product_count=len(pair[0]),all_inputs_unchanged=True,source_report=pin(proof_raw),partition=pin(read(units/'partition.json')),partition_units=unit_count,inputs=inputs,builder_pins=C['builder_pins'],parent_producers_regenerated_here=False,previous_numerical_qualification_transferred=False)
