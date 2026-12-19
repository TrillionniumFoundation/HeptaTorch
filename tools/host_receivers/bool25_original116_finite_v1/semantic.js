function createBool25FiniteSemanticReader(S, UTF8, Wire, Owner, Trajectory, Reference) {
 "use strict";
 const {need,same,keys,id,bytesEqual}=S;
 const CODE_FIELDS=["co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize","co_flags","co_code","co_consts","co_names","co_varnames","co_filename","co_name","co_qualname","co_firstlineno","co_lnotab","co_linetable","co_exceptiontable","co_freevars","co_cellvars"];
 function codeMap(value,label){
  need(value&&typeof value==="object"&&!Array.isArray(value)&&Object.keys(value).length>0,"complete original code map "+label);
  let functions=0,nested=0;
  function visit(v){
   if(!v||typeof v!=="object")return;
   if(Object.hasOwn(v,"code")){
    keys(v,["code"],"whole original CodeType wrapper");keys(v.code,CODE_FIELDS,"all nineteen original CodeType fields preserved");nested++;
    need(v.code.co_filename&&v.code.co_name&&v.code.co_consts,"original filename name and recursive constants retained");
   }
   for(const x of Object.values(v)){if(Array.isArray(x)){for(const y of x)visit(y);}else visit(x);}
  }
  for(const [name,code]of Object.entries(value)){need(typeof name==="string"&&code&&Object.hasOwn(code,"code"),"every named original complete code");functions++;visit(code);}
  return{top_level_functions_or_methods:functions,all_recursive_code_objects:nested,all_nineteen_fields_retained:true,co_filename_removed:false};
 }
 function sourceAssociation(sourceAdmission,native,pure,reference,profile,sourceInput){
  need(sourceAdmission.status==="PASS_COMPLETE_BOOL_NOT25_SOURCE_ONLY"&&same(sourceAdmission.source,Owner.SOURCE)&&sourceAdmission.HIA_executed===false&&sourceAdmission.compiler_executed===false&&sourceAdmission.native_executed===false&&sourceAdmission.Torch_executed===false&&sourceAdmission.original_inputs_unchanged===true,"entire original source admission and honest source-only scope");
  const actual=sourceAdmission.complete_actual_source_code,protocol=sourceAdmission.complete_original_protocol_code;
  const names=["cases.py","observer.py","torch_case.py","native.py","replay.py","reference.py","qualify.py","cold_binding.py","receipt_materialize.py","receipt_download.py"];
  keys(actual,names,"all ten actual source admission module groups");keys(protocol,["runner","protocol","owner","cas"],"all four original source admission protocol groups");
  const counts={};
  for(const k of names)counts[k]=codeMap(actual[k],k);for(const k of Object.keys(protocol))counts[k]=codeMap(protocol[k],k);
  const n=native.complete_actual_code,r=reference.complete_actual_code;
  keys(n,["cases","observer","failure","runner","protocol","owner","cas"],"all complete actual native code groups");keys(r,["helper","cases","adapter"],"all complete actual reference code groups");
  need(same(n.cases,actual["cases.py"])&&same(n.observer,actual["observer.py"])&&["runner","protocol","owner","cas"].every(k=>same(n[k],protocol[k])),"all six entire admitted native code maps including filenames");
  need(same(r.cases,actual["cases.py"])&&same(r.adapter,actual["torch_case.py"]),"both entire admitted reference code maps including filenames");
  for(const [label,map]of[["unassociated failure",n.failure],["unassociated reference-helper",r.helper],["unassociated original-reference",reference.complete_original_observer_code]])counts[label]=codeMap(map,label);
  const inputMap=sourceAdmission.complete_local_inputs;
  need(inputMap&&same(inputMap,sourceAdmission.captured_inputs),"whole original source-admission final custody equals captured inputs");
  const sourceBindings=[];
  for(const row of profile.complete_original_source_bindings){
   const original=sourceInput.complete_original_sources[row.role];
   need(original&&same(S.id(UTF8.encode(original.complete_source)),row.identity),"complete original source in this reader "+row.role);
   const candidates=Object.entries(inputMap).filter(([path])=>path.endsWith("/"+row.path));
   need(candidates.length===1&&same(candidates[0][1].identity,row.identity),"entire staged source admission role and identity "+row.role);
   sourceBindings.push({role:row.role,original_path:candidates[0][0],identity:row.identity,original_physical:candidates[0][1].physical});
  }
  const expected={a:profile.expected_complete_source_binding,b:profile.expected_complete_source_binding};
  need(same(native.complete_current_source_binding,expected)&&same(native.complete_bool_not25_contract_source,expected),"both whole original3435 source and exact3434 inverse report objects");
  need(same(native.complete_owner_source_abi,{a:profile.expected_complete_owner_ABI,b:profile.expected_complete_owner_ABI}),"all69 original complete Owner ABI body identities both sides");
  need(same(profile.expected_complete_source_binding.source,Owner.SOURCE)&&Object.keys(profile.expected_complete_owner_ABI.complete_functions).length===69,"no later source image identity inherited");
  return{complete_source_bindings:sourceBindings,complete_code_map_censuses:counts,entire_admission_native_reference_maps_compared:true,complete_original19_fields_and_filenames_preserved:true,complete_original_HIA_bytes_reparsed_this_pass:false,complete_four_independent_compilation_association_gaps:profile.complete_code_association_obligations.remaining_independent_source_compilation_association,independent_CPython_compilation_executed:false};
 }
 function read(inputFiles,profile,sourceInput){
  need(inputFiles instanceof Map&&profile.schema==="heptatorch.bool25-original116-finite-reader.profile.v1"&&profile.member_count===116&&profile.member_bytes===3981850,"exact original116 source-owned reader profile");
  const names=profile.complete_required_members.map(x=>x.name),required=new Map(profile.complete_required_members.map(x=>[x.name,x]));
  need(required.size===116&&same([...inputFiles.keys()].sort(),names.slice().sort()),"all116 whole selected original members no omissions extras or duplicate names");
  let total=0;const reads=[];
  for(const row of profile.complete_required_members){const raw=inputFiles.get(row.name);S.bind(raw,row.identity,"entire fixed original member "+row.name);total+=raw.length;reads.push({name:row.name,identity:id(raw)});}
  need(total===3981850,"whole116 exact raw byte total");
  const used=new Set(),files=name=>{need(required.has(name),"only explicitly fixed original member path");used.add(name);return inputFiles.get(name);};
  const parse=name=>S.json(files(name));
  S.bind(UTF8.encode(sourceInput.complete_fixture),{bytes:11240,sha256:"75927814da40aafc663fb29afeb087e49c703fade89caed322ac4aa4de7dbfb0"},"whole original immutable fixture");
  const fixture=S.json(UTF8.encode(sourceInput.complete_fixture));
  need(fixture.schema==="heptatorch.bool-not25-native3435.fixtures.v1"&&fixture.cases.length===1,"one entire original fixed fixture");
  const item=fixture.cases[0],math=Reference.independentMath(item);
  const native=parse("selected/application/native/report.json"),pure=parse("selected/application/pure/report.json"),reference=parse("selected/application/reference/report.json");
  const admission=parse(profile.source_admission_path);
  const reconstructed=parse("selected/reconstructed-source/source-admission.json"),workflowContext=parse("selected/reconstructed-source/workflow-source-context.json");
  need(native.schema==="heptatorch.bool-not25.native.v1"&&native.status==="PASS_BOOL_NOT25_CURRENT3435_DOUBLE_COLD_NATIVE_TRAJECTORIES"&&native.native_executed===true&&native.Torch_executed===false&&native.public_frames===52&&native.complete_owner_observations===64&&native.original_protocol_refusals===6&&native.original_finish_EOF_for_all_2===true&&native.cases.length===2,"whole original actual native scope");
  need(pure.schema==="heptatorch.bool-not25.native-pure.v1"&&pure.status==="PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF"&&pure.public_frames===52&&pure.complete_owner_observations===64&&pure.original_refusals===6&&pure.trajectories.length===2&&pure.native_executed_by_reader===false&&pure.Torch_executed_by_reader===false,"whole original pure replay scope");
  const sourceProof=sourceAssociation(admission,native,pure,reference,profile,sourceInput);
  const lock=S.json(UTF8.encode(sourceInput.complete_oracle_lock.raw)),diagnostic=S.json(UTF8.encode(sourceInput.complete_original_sources["original-diagnostic.json"].complete_source));
  S.bind(UTF8.encode(sourceInput.complete_oracle_source.raw),{bytes:61783,sha256:"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"},"whole original eleven-predicate source");
  S.bind(UTF8.encode(sourceInput.complete_oracle_lock.raw),{bytes:5018,sha256:"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"},"whole original oracle lock");
  const referenceProof=Reference.referenceScope(reference,lock,diagnostic,item);
  const replayed=[],runs=[],comparisons=[];
  for(let index=0;index<2;index++){
   const side=index===0?"a":"b",prefix="selected/application/native/"+side+"/00",record=native.cases[index];
   need(record.variant===side&&record.index===0&&record.name===item.recipe.name&&record.status==="PASS_NATIVE_TRAJECTORY"&&record.launch_attempted===true&&record.native_executed===true&&record.complete_response_observed===true,"one actual original successful native process per cold role");
   need(same(parse(prefix+"/report.json"),record),"whole per-process original report equals parent record");
   const run=new Trajectory.Replay(prefix,files,names,record),actual=Trajectory.execute(run,item);
   const actualRaw=files(prefix+"/trajectory.json");S.bind(actualRaw,record.trajectory_identity,"whole original recorded trajectory identity");
   need(same(actual,S.json(actualRaw)),"entire original recorded trajectory reconstructed from Owner and wire bytes");
   const storage=run.finish(),row={variant:side,index:0,trajectory:actual,complete_owner_storage:storage};
   need(same(row,pure.trajectories[index]),"every complete original pure trajectory and Writer statistic");
   replayed.push(row);runs.push(run);comparisons.push({variant:side,...Reference.compareTrajectory(actual,reference.trajectories[0],item)});
  }
  need(same(replayed[0].trajectory,replayed[1].trajectory)&&same(comparisons[0].comparison,comparisons[1].comparison),"whole original dual-native trajectory and comparison equivalence");
  const paired=[];
  for(let ordinal=0;ordinal<32;ordinal++){
   const a=runs[0].witnesses[ordinal],b=runs[1].witnesses[ordinal],al=runs[0].live[ordinal],bl=runs[1].live[ordinal];
   need(a&&b&&al.live===1&&bl.live===1&&["label","frame","sha256","length"].every(k=>same(a[k],b[k])),"complete paired original Owner roles and identities");
   const left=runs[0].cas.get(a.sha256,a.length),right=runs[1].cas.get(b.sha256,b.length);
   need(bytesEqual(left,right)&&same(id(left),{bytes:a.length,sha256:a.sha256}),"all raw original paired Owner bytes equal");
   paired.push({case:0,ordinal,label:a.label,frame:a.frame,identity:id(left),entire_raw_bytes_compared:true,a_pointer:a.pointer,b_pointer:b.pointer,process_pointer_addresses_compared:false});
  }
  const pairedWire={};
  for(const n of["requests.frames.bin","responses.frames.bin"]){
   const a=files("selected/application/native/a/00/transport/"+n),b=files("selected/application/native/b/00/transport/"+n);
   need(bytesEqual(a,b),"every original paired transport byte");pairedWire[n]=id(a);
  }
  need(runs.reduce((n,r)=>n+r.calls,0)===52&&runs.reduce((n,r)=>n+r.owners,0)===64&&runs.reduce((n,r)=>n+r.rollbacks,0)===6&&comparisons.reduce((n,r)=>n+r.comparison.compared_complete_tensors,0)===10&&paired.length===32,"all52 original frames64 Owner observations6 refusals10 tensor comparisons32 whole pairs");
  need(runs[0].record.initial_process.ppid===runs[1].record.initial_process.ppid&&runs.every(r=>r.record.initial_process.ppid===r.record.final_process.ppid),"same reported native observer parent across both children and snapshots");
  need(same([...used].sort(),names.slice().sort()),"every one of116 selected original members consumed");
  return{schema:"heptatorch.bool25-original116.finite-semantic-receipt.v1",status:"PASS_FINITE_ORIGINAL_BOOL25_NUMERICAL_OWNER_PROTOCOL_BYTES_ONLY",original_application:profile.original_application,whole_original_ZIP:profile.whole_original_ZIP,complete_original_member_reads:reads,whole_member_count:116,whole_member_bytes:total,complete_reconstructed_trajectories:replayed,complete_reference_comparisons:comparisons,complete_paired_Owner_states:paired,complete_paired_wire:pairedWire,independent_exact_math:math,complete_source_code_associations:sourceProof,complete_reference_report_predicates:referenceProof,complete_preserved_reconstruction_reports:{source_admission:reconstructed,workflow_source_context:workflowContext},actual_native_processes_in_original_reports:2,actual_Torch_trajectories_in_original_reports:1,actual_public_frames_reconstructed:52,complete_Owner_observations_reconstructed:64,complete_paired_Owner_states_compared:32,actual_refusals_reconstructed:6,complete_tensor_comparisons:10,original14fields:Owner.FIELDS,raw_native_observer_supervisor_receipt_recomputed:false,raw_private_wheel_environment_recomputed:false,large_outer_qualification_report_joined:false,four_independent_CPython_compilation_associations_closed:false,separate_window1_receipt:profile.separate_window1_receipt,window0_packet_scoped_false_not_global_window1_absence:true,original_global_failures_reclassified:false,full_PyTorch_qualified:false,runtime_qualified:false,qualification:"HOLD_FULL_ORIGINAL_SOURCE_PROCESS_PRIVATE_WHEEL_AND_OUTER_REPORT_JOIN",archived_code_executed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,refs_written:false,...S.report()};
 }
 return Object.freeze({read,sourceAssociation,codeMap});
}
