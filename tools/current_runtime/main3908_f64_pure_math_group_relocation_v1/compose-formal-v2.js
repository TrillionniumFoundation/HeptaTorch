"use strict";
function createF64PureMathGroupFormalImage(U,T,JTools) {
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 const parentCore=4005,parentNative=4033,parentExports=4016;
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.blob_sha||a.blob_sha===b.blob_sha);
 function compose(C,P,K,records,probeRaw,destinations,capture,J,R) {
  if(typeof capture!=="function")throw Error("complete per-output capture required");
  const checks=[],check=(v,m)=>{if(!v)throw Error("verified4005 scalar-view44 SOURCE successor: "+m);checks.push(m);};
  check(R&&typeof R.source_raw==="string"&&typeof R.plan_raw==="string"&&typeof R.component_raw==="string"&&Array.isArray(R.currentRecords)&&Array.isArray(R.modelCandidates),"explicit complete R4 and authored six-move inputs");
  const relocationComponent=K,relocation=JSON.parse(R.component_raw),r4Source=JSON.parse(R.source_raw),r4Plan=JSON.parse(R.plan_raw),relocationRevision=K.pure_math_group_revision;
  check(same(U.identity(encode(K)),{blob_sha:"e01b8c6b70d9ef5b69727668a52127c2c121dfa9",bytes:945069,sha256:"bacbba5c7d302d58e6b93a473d67b7bafa1335d270bbe508f54d5d2cb99daa45"}),"exact complete formal R5 placement");
  check(same(U.identity(R.component_raw),{blob_sha:"4d3cca1060c48a486a065c7e7c77431e283b944f",bytes:215936,sha256:"8742cc6c35661a4ccb5eb4dec02acddff0d4ac1260642062425e9ace1ef60e2b"})&&relocation.schema==="heptatorch.pure-math-six-function-relocation.v1","whole fixed authored mathematical relocation");
  check(same(U.identity(R.source_raw),{blob_sha:"c94d35bc60516b83316abdb89c28e8f8280645ee",bytes:174623,sha256:"2a3f0530ce07f749344b123b9bfd25dc525803015affcff346c0d1107bde1447"})&&same(U.identity(R.source_raw),relocation.source_contract),"whole exact current R4 SOURCE");
  check(same(U.identity(R.plan_raw),{blob_sha:"4e78fa3dc8d51996c1b5aab0a794506dc9e86e9a",bytes:4520925,sha256:"01de86b43af0563da1568518813117396418c08fdabd43549e0c317777b478d7"})&&same(U.identity(R.plan_raw),relocationRevision.complete_plan_before),"whole exact current R4 ordered plan");
  check(relocation.replacements.length===0&&relocation.additions.length===0&&relocation.moves.length===6&&encode(relocation.moves.map(x=>x.name))===encode(["native_elu_fma64","f64tanh3136_previous_avx512_word","f64tanh3136_avx2_q0","f64tanh3136_avx2_q1","f64tanh3136_avx2_q2","f64tanh3136_avx2_q3"]),"only six complete unchanged mathematical bodies");
  check(encode(K.moves.slice(1))===encode(relocation.moves)&&relocationRevision.original_move_count===1&&relocationRevision.appended_moves===6&&relocationRevision.body_edits===0&&relocationRevision.added_functions===0,"exact cumulative seven moves and no body edits");
  check(encode(relocationRevision.complete_inverse.remove_keys)===encode(["pure_math_group_revision"])&&relocationRevision.complete_inverse.slice_moves_to===1,"exact whole current placement inverse recipe");
  const jointComponent=JSON.parse(encode(K));jointComponent.moves=jointComponent.moves.slice(0,1);delete jointComponent.pure_math_group_revision;
  check(same(U.identity(encode(jointComponent)),{blob_sha:"bc62822ad5abf41f3f0f69b2e79321cec4ffe0b8",bytes:730976,sha256:"57a8488d71befd31f42d75302180a57c1ca148585e1f19ce8e62269460ae4100"})&&same(U.identity(encode(jointComponent)),relocationRevision.component_before),"entire immutable R4 placement exactly recovered");
  const r4Parsed=[],r4ParsedByName={},r4RawByName={},r4CoreBodies={},r4CoreHomes={};
  check(R.currentRecords.length===64&&r4Source.complete_units.length===64,"all64 complete current units");
  for(let i=0;i<R.currentRecords.length;i++){
   const q=R.currentRecords[i],pin=r4Source.complete_units[i],p=T.parse(q.raw),header=q.name==="rng03"?"tensor_rng_frozen03":q.name==="owners"?"tensor_generator_owners01":q.name;
   check(q.name===pin.name&&same(p.identity,pin)&&p.name===header,"whole current R4 unit and exact header "+q.name);
   p.program_header=p.name;p.name=q.name;r4Parsed.push(p);r4ParsedByName[q.name]=p;r4RawByName[q.name]=q.raw;
   const row=r4Plan.unit_roster.find(x=>x.name===q.name);
   check(row&&encode(row.definition_order)===encode(p.rows.filter(x=>!x.external).map(x=>x.name))&&encode(row.exports)===encode(p.exports),"complete current R4 definition/export order "+q.name);
   if(q.name!=="rng03"&&q.name!=="owners")for(const f of p.rows.filter(x=>!x.external)){check(!r4CoreBodies[f.name],"one current whole core body "+f.name);r4CoreBodies[f.name]=q.raw.slice(f.offset,f.end);r4CoreHomes[f.name]=q.name;}
  }
  check(Object.keys(r4CoreBodies).length===4005,"complete current R4 core population");
  check(relocation.before_units.length===4&&encode(relocation.before_units.map(x=>x.name).sort())===encode(["main_callforward_3908_v1_15","main_callforward_3908_v1_19","main_callforward_3908_v1_27","main_callforward_3908_v1_61"]),"exact four mathematical source/destination units");
  for(const pin of relocation.before_units)check(same(U.identity(r4RawByName[pin.name]),pin),"complete authored before unit "+pin.name);
  for(const m of relocation.moves)check(r4CoreHomes[m.name]===m.from_unit&&m.to_unit==="main_callforward_3908_v1_61"&&r4CoreBodies[m.name]===m.body&&same(U.identity(m.body),m.identity),"whole current mathematical body and exact home "+m.name);
  const mathModuleOrder=relocation.complete_module_order,mathModulePosition=Object.fromEntries(mathModuleOrder.map((name,i)=>[name,i]));
  check(mathModuleOrder.length===64&&new Set(mathModuleOrder).size===64&&R.currentRecords.every(q=>Object.hasOwn(mathModulePosition,q.name))&&encode(mathModuleOrder)===encode(relocationRevision.complete_module_order),"explicit complete candidate module order");
  const modelUnits={};
  check(R.modelCandidates.length===4&&relocation.candidate_units.length===4,"all four complete model candidate bodies retained");
  for(const q of R.modelCandidates){const row=relocation.candidate_units.find(x=>x.source.name===q.name),p=T.parse(q.raw);check(row&&same(p.identity,row.source)&&p.name===q.name&&!modelUnits[q.name],"whole authored model candidate "+q.name);modelUnits[q.name]={raw:q.raw,parsed:p,pin:row.source};}
  check(J&&JTools&&typeof JTools.extend==="function"&&J.input&&J.raws&&Array.isArray(J.currentRecords),"explicit complete current snapshot and two author sources");
  check(same(U.identity(J.raws.source),{blob_sha:"4880f22e98a0bb257e84f249963fdb56172e90b6",bytes:147525,sha256:"65063f3c6a916e335b2335751bc820b6a43aaf0099c8f2ffd21937138d22eedd"})&&same(U.identity(J.raws.placement),{blob_sha:"11f14c58dd9ce4913c68ab4ad19fb9b0c0b8c283",bytes:571153,sha256:"fa530a9a39597357cfd1df568e7129d46216100c0302df543c0d6caacb895b4e"}),"exact immediate published SOURCE and complete cumulative placement");
  const authorPins=[
   {blob_sha:"fb303923f73a38ce1d8b566a8cbd8b3c2711afa0",bytes:237355,sha256:"6f7b28ec1f982cc3a21ba62e2c6b7736d5255a6f0ec793f5ac6689817d65ab0b"},
   {blob_sha:"ab9f3e6bceae5cdf58129b576c1aa0e719a343a6",bytes:162796,sha256:"f39cc6e5f2779048fe2f812145f8c664e555b248ca7bca8707193d7348bfa0cd"}

  ];
  for(let i=0;i<2;i++)check(same(U.identity(J.raws[["sub","mse"][i]]),authorPins[i]),"whole final joint author "+i);
  let regeneratedPlacement;
  const jointDerivation=JTools.extend(J.input,J.raws,J.currentRecords,records,(role,value)=>{capture("joint-placement:"+role,value);if(role==="complete-placement")regeneratedPlacement=value;});
  check(regeneratedPlacement===encode(jointComponent)&&same(U.identity(regeneratedPlacement),jointDerivation.component),"entire cumulative joint placement deterministically regenerated and all old layers restored");
  const historicalK=JSON.parse(J.raws.placement),historicalS=JSON.parse(J.raws.source),historicalP=JSON.parse(J.raws.plan);
  const historicalParsed={},historicalBodies={},historicalRawByName={};
  for(let i=0;i<J.currentRecords.length;i++){
   const q=J.currentRecords[i],pin=historicalS.complete_units[i],p=T.parse(q.raw);
   check(q.name===pin.name&&same(p.identity,pin),"entire current published64 unit "+q.name);
   historicalParsed[q.name]=p;historicalRawByName[q.name]=q.raw;
   if(q.name!=="rng03"&&q.name!=="owners")for(const r of p.rows.filter(r=>!r.external)){
    check(!historicalBodies[r.name],"one whole current function "+r.name);historicalBodies[r.name]=q.raw.slice(r.offset,r.end);
   }
  }
  check(Object.keys(historicalBodies).length===4005&&same(U.identity(J.raws.plan),jointComponent.joint_revision.current_plan),"complete actual current4005 bodies and ordered physical plan");
  K=historicalK;
  check(records.length===64&&C.complete_units.length===64,"complete64 fixed parent units");
  check(K.schema==="heptatorch.f64-opcode17-kind44.placement-component.v1"&&K.status==="SOURCE_CANDIDATE_NATIVE_AND_COMPLETE_IMAGE_PENDING"&&K.source_only===true&&K.native_execution===false&&K.actual_CPython===false&&K.actual_Torch===false,"exact SOURCE-only inline view44 with explicit whole-body placement");
  check(Array.isArray(K.replacements)&&encode(K.replacements.map(r=>r.name))===encode(["view","saved6prefix_v1_prepare","binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward","unifiedhalf2876_previous_command_argument","rankndetach3227_previous_detach"])&&Array.isArray(K.additions)&&K.additions.length===0&&Array.isArray(K.moves)&&K.moves.length===1&&K.moves[0].name==="tosgd_try_previous_drop"&&K.moves[0].from_unit==="main_callforward_3908_v1_50"&&K.moves[0].to_unit==="main_callforward_3908_v1_51","exact original view plus seven corrective replacements and one historical unchanged exported-body move with no additions");
  check(K.scope.opcode===17&&K.scope.dtype===4&&encode(K.scope.ranks)===encode([0,1,2,3,4])&&K.scope.preexisting_valid_and_contiguous_checks===true&&K.scope.cases46_47_unchanged===true&&K.scope.deterministic_inline===true,"fixed finite existing F64 view44 selected domain and unchanged case constructors");
  check(new Set(K.replacements.map(r=>r.name)).size===K.replacements.length&&new Set(K.additions.map(r=>r.name)).size===K.additions.length,"no repeated declared function changes");
  check(same(U.identity(encode(C)),{blob_sha:"e5677da5c4abe9898a10f1e7f991efa25e0a5744",bytes:112920,sha256:"32783d334f5c03d186c902e1858aaed27f8c0b7bcdf9fa99a2554b352f0bf8bc"})&&K.basis.published_scalar_source==="effa45fc8434b7552eea261d5bb4b6bccc38dcff","exact complete published parent4005 SOURCE contract");
  const admissionNames=["unifiedhalf2876_previous_command_argument","rankndetach3227_previous_detach"];
  const admissionPins=[
   {blob_sha:"95bb5f2c629934001e0b211c5141eb719bf6c2c6",bytes:21275,sha256:"ac54ba07737a70813e76a8c1aac91384e561b6c641cab9b1c593886110b243c6"},
   {blob_sha:"c77120546975275c0c7d690701a4b2e2bc748a6d",bytes:10828,sha256:"233f9a36127498badfec1536caaf03dcb719dd8959b849e07f6a4478946f337d"}
  ],fr=K.forward_parameter_revision,fi=K.complete_forward_parameter_inverse;
  check(fr.schema==="heptatorch.view44.forward16-17-parameter-detach.corrective-revision.v1"&&encode(fr.replacements)===encode(admissionNames)&&fr.additions.length===0&&fr.new_moves.length===0&&fr.exact_edits===2&&fr.qualification_transferred===false,"two exact new forward/Parameter replacements and no qualification transfer");
  check(same(fr.current_published_source_contract,{blob_sha:"e50be32a84dd75cee475de34595d56c002b41570",bytes:119398,sha256:"603abbc79deaa42f108fd714490d157b71c544eb3627af83418918bb8f7f3097"})&&same(fr.current_published_source,{blob_sha:"d13bb0efb7b5e3e7c910795cba57de65d7520fdd",bytes:13295121,sha256:"32d62e075787f2f4e51efe96f52c4bbbd2e50def5be72ac94f3985581a1349d5"})&&fr.current_published_units.length===64,"exact published Saved/Sub source and64 current unit identities");
  check(K.forward_parameter_component_sources.length===2,"two whole immutable forward/Parameter sources");
  const newSources=K.forward_parameter_component_sources.map((r,i)=>{check(same(r.pin,admissionPins[i])&&same(U.identity(r.complete_raw),admissionPins[i]),"whole authored forward/Parameter source "+i);return JSON.parse(r.complete_raw);});
  const fa=newSources[0].replacements[0],da=newSources[1].changes[0];
  check(newSources[0].replacements.length===1&&newSources[0].additions.length===0&&newSources[0].moves.length===0&&newSources[1].changes.length===1&&newSources[1].added_functions.length===0&&newSources[1].removed_functions.length===0,"entire two authored change populations");
  const admissionRows=[
   {name:fa.name,unit:fa.unit_name,source_unit:fa.unit_before,source_range:fa.before_range,before:fa.before,after:fa.after,edits:fa.edits},
   {name:da.name,unit:da.unit,source_unit:newSources[1].baseline.complete_unit,source_range:[da.range.start,da.range.end],before:da.complete_before,after:da.complete_after,edits:da.edits}
  ];
  for(let i=0;i<2;i++){
   const a=admissionRows[i],r=K.replacements[6+i],source=records.find(q=>q.name===a.unit);
   check(source&&same(U.identity(source.raw),a.source_unit)&&source.raw.slice(...a.source_range)===a.before,"whole actual admission before unit/range "+a.name);
   let value=a.before;const normalized=[];
   for(const e of a.edits){check(value.split(e.before).length===2,"unique admission edit "+a.name);normalized.push({offset:value.indexOf(e.before),before:e.before,after:e.after,before_identity:U.identity(e.before),after_identity:U.identity(e.after)});value=value.replace(e.before,e.after);}
   check(value===a.after&&r.name===a.name&&r.unit===a.unit&&same(r.source_unit,a.source_unit)&&encode(r.source_range)===encode(a.source_range)&&r.before===a.before&&r.after===a.after&&encode(r.edits)===encode(normalized),"entire authored admission after and exact normalized fragments "+a.name);
  }
  check(fi.original_replacement_count===6&&encode(fi.added_body_map_keys)===encode(admissionNames)&&encode(fi.removed_keys)===encode(["forward_parameter_revision","forward_parameter_component_sources","complete_forward_parameter_inverse"]),"exact whole placement inverse to published Saved/Sub component");
  const previousPlacement=JSON.parse(encode(K));previousPlacement.replacements=previousPlacement.replacements.slice(0,6);
  for(const name of admissionNames)delete previousPlacement.body_map[name];
  for(const key of fi.removed_keys)delete previousPlacement[key];
  check(same(U.identity(encode(previousPlacement)),fi.placement_before)&&same(U.identity(encode(previousPlacement)),{blob_sha:"f991d7539adbf74bde3f3836bff03b9e0109a6ca",bytes:479469,sha256:"ecdd4b026b0b2fc8372d504659fbe296694d93d2e8d64d56aff1f18ef3fa5f13"}),"whole prior Saved/Sub placement restored byte for byte");
  const correctiveNames=["saved6prefix_v1_prepare","binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"];
  const correctivePins=[
   {blob_sha:"47ba3d04f38593e5cd4e936186a7d0f3d480026f",bytes:32944,sha256:"f915c2145ef17b891f9453b30fe229dd680ef07a3fa3f726c0f1b0d5ba3124f2"},
   {blob_sha:"cd1cb0e33b6ac898bd43c072846ae65db486b068",bytes:186106,sha256:"ec1117f567c5b7f28b7864bbdfdf16befcfd173257741bca951d908c7e8fe633"}
  ];
  check(K.corrective_revision.schema==="heptatorch.view44.retained-saved6-f64-sub.corrective-revision.v1"&&encode(K.corrective_revision.replacements)===encode(correctiveNames)&&K.corrective_revision.additions.length===0&&K.corrective_revision.new_moves.length===0&&K.corrective_revision.exact_corrective_edits===8&&K.corrective_revision.qualification_transferred===false,"exact corrective scope, eight reversible edits and no qualification transfer");
  check(K.corrective_component_sources.length===2,"two whole authored corrective components");
  const correctiveSources=K.corrective_component_sources.map((r,i)=>{
   check(same(U.identity(r.complete_raw),correctivePins[i])&&same(r.pin,correctivePins[i]),"whole immutable authored corrective component "+i);
   return JSON.parse(r.complete_raw);
  });
  const authoredSaved=correctiveSources[0].replacements[0],savedEdit=authoredSaved.edits[0];
  check(correctiveSources[0].replacements.length===1&&correctiveSources[0].additions.length===0&&correctiveSources[0].moves.length===0&&authoredSaved.name===correctiveNames[0],"whole Saved6 author scope");
  const authoredRows=[{name:authoredSaved.name,unit:authoredSaved.unit,source_unit:authoredSaved.source_unit,source_range:authoredSaved.source_range,before:authoredSaved.before,after:authoredSaved.after,edits:[{before:savedEdit.before_exact,after:authoredSaved.after.slice(...savedEdit.after_exact_from_complete_after_range)}]},
   ...correctiveSources[1].complete_replacements.map(r=>({name:r.name,unit:r.source_unit.name,source_unit:r.source_unit,source_range:[r.start,r.end],before:r.complete_before,after:r.complete_after,edits:r.literal_edits}))];
  check(authoredRows.length===5&&encode(authoredRows.map(r=>r.name))===encode(correctiveNames),"exact actual Saved6 and subtraction functions");
  for(let i=0;i<authoredRows.length;i++){
   const a=authoredRows[i],r=K.replacements[i+1],source=records.find(q=>q.name===a.unit);
   check(source&&same(U.identity(source.raw),a.source_unit)&&source.raw.slice(...a.source_range)===a.before,"whole authored before unit and exact range "+a.name);
   let value=a.before;const normalized=[];
   for(const e of a.edits){
    check(value.split(e.before).length===2,"unique complete authored corrective edit "+a.name);
    normalized.push({offset:value.indexOf(e.before),before:e.before,after:e.after,before_identity:U.identity(e.before),after_identity:U.identity(e.after)});
    value=value.replace(e.before,e.after);
   }
   check(value===a.after&&r.name===a.name&&r.unit===a.unit&&encode(r.source_range)===encode(a.source_range)&&same(r.source_unit,a.source_unit)&&r.before===a.before&&r.after===a.after&&encode(r.edits)===encode(normalized),"entire authored corrective after and literal normalization "+a.name);
  }
  const restoredPlacement=JSON.parse(encode(previousPlacement)),ci=K.complete_corrective_inverse;
  check(ci.original_replacement_count===1&&encode(ci.added_body_map_keys)===encode(correctiveNames)&&encode(ci.removed_keys)===encode(["corrective_revision","corrective_component_sources","complete_corrective_inverse"]),"complete corrective metadata inverse recipe");
  restoredPlacement.replacements=restoredPlacement.replacements.slice(0,1);
  for(const name of correctiveNames)delete restoredPlacement.body_map[name];
  for(const key of ci.removed_keys)delete restoredPlacement[key];
  check(same(U.identity(encode(restoredPlacement)),ci.placement_before)&&same(U.identity(encode(restoredPlacement)),{blob_sha:"9d8a4755ab104ae882fbd28e861e75c98dae8ca1",bytes:55113,sha256:"033176c8e923031b5aed6555271bb8201414c4f02cb94dae9526fb9144e6c0d7"}),"entire original view44 placement component exactly recovered");
  const restoredAuthored=restoredPlacement;restoredAuthored.schema=K.complete_authored_inverse.schema_before;restoredAuthored.moves=K.complete_authored_inverse.moves_before;
  check(encode(K.complete_authored_inverse.removed_keys)===encode(["authored_component","parent_source_contract","placement_boundary","complete_authored_inverse"]),"exact authored component inverse keys");
  for(const key of K.complete_authored_inverse.removed_keys)delete restoredAuthored[key];
  check(same(U.identity(encode(restoredAuthored)),K.authored_component)&&same(U.identity(encode(restoredAuthored)),{blob_sha:"e092e560ae71b3f69c3926116b01edfa9c4dbcd7",bytes:48869,sha256:"ce3c45cabfc5c679fa481c22aec7df6b70d3dba388771727682cada6a582d767"})&&same(U.identity(encode(C)),K.parent_source_contract),"complete original authored view component and exact parent contract remain bound");
  K=relocationComponent;
  const replacements=K.replacements.length,added=K.additions.length,newCore=parentCore+added,newNative=parentNative+added,newExports=parentExports+added;
  const moveRows=K.moves===undefined?[]:K.moves,moved=new Map();
  check(Array.isArray(moveRows)&&new Set(moveRows.map(r=>r.name)).size===moveRows.length,"unique explicit whole-body moves");
  check(P.complete_counts.core_functions===parentCore&&P.complete_counts.native_definitions===parentNative&&P.complete_counts.global_exports===parentExports,"exact current4005 complete baseline plan");
  check(C.complete_counts.core_functions===parentCore&&C.complete_counts.native_definitions===parentNative&&C.complete_counts.global_exports===parentExports&&C.complete_counts.all_calls===45141&&C.complete_counts.external_calls===32455,"exact current4005 parent SOURCE population");
  const oldUnits=[],oldBodies={},oldRows={},oldCore=[],support=[];
  for(let i=0;i<records.length;i++){
   const q=records[i],pin=C.complete_units[i];
   check(q.name===pin.name&&same(U.identity(q.raw),pin),"whole exact parent unit "+pin.name);
   const parsed=T.parse(q.raw);
   const header=q.name==="rng03"?"tensor_rng_frozen03":q.name==="owners"?"tensor_generator_owners01":q.name;
   check(parsed.name===header,"exact original source module header "+q.name);
   parsed.program_header=parsed.name;parsed.name=q.name;
   const roster=P.unit_roster.find(r=>r.name===q.name);
   check(roster&&roster.metrics.signatures===parsed.rows.length&&roster.metrics.blocks===parsed.blocks&&roster.metrics.instructions===parsed.instructions,"complete original compiler population "+q.name);
   const definitions=parsed.rows.filter(r=>!r.external);
   check(encode(roster.definition_order)===encode(definitions.map(r=>r.name))&&encode(roster.exports)===encode(parsed.exports),"complete original definition and export order "+q.name);
   for(const r of definitions){
    const isSupport=q.name==="rng03"||q.name==="owners";
    if(isSupport)support.push(q.name+"/"+r.name);else oldCore.push(r.name);
    if(!isSupport||parsed.exports.includes(r.name)){
     check(!oldRows[r.name],"unique complete exported provider "+r.name);
     oldRows[r.name]={...r,unit:q.name};oldBodies[r.name]=q.raw.slice(r.offset,r.end);
    }
   }
   oldUnits.push(parsed);
  }
  check(oldCore.length===parentCore&&support.length===28,"all4005 core and28 support bodies");
  const target="mse_f64_v1_run",targetDeclarations=oldUnits.flatMap(p=>p.rows.filter(r=>r.name===target).map(r=>({unit:p.name,row:r}))),targetCallers=oldUnits.flatMap(p=>p.rows.filter(r=>!r.external&&r.calls.includes(target)).map(r=>({unit:p.name,row:r,occurrences:r.calls.filter(n=>n===target).length})));
  check(targetDeclarations.length===1&&targetDeclarations[0].unit==="main_callforward_3908_v1_49"&&!targetDeclarations[0].row.external,"all64 declarations bind exactly one local private implementation and no imported ABI");
  check(targetCallers.length===1&&targetCallers[0].unit==="main_callforward_3908_v1_49"&&targetCallers[0].row.name==="mse_f64_v1_backward"&&targetCallers[0].occurrences===1,"all64 complete caller census binds the one repaired local call");
  check(oldBodies.mse_f64_v1_backward.includes('call(run_s,run_trace,run_work,run_grads,run_marks,run_node,run_retain,run_expected) {"function":"mse_f64_v1_run"}')&&encode(oldRows.mse_f64_v1_run.ABI.parameters)===encode(["mutbuf","u64","u64","u64","u64","u64","u64","u64"]),"preserve the repaired single-mutbuf private run and one caller");
  for(const p of K.protected_functions){
   const source=records.find(q=>q.name===p.unit.name);
   check(source&&same(U.identity(source.raw),p.unit),"whole protected source unit "+p.name);
   check(source.raw.slice(p.range[0],p.range[1])&&same(U.identity(source.raw.slice(p.range[0],p.range[1])),p.body_identity),"complete exact protected source range "+p.name);
  }
  for(const [name,ABI] of Object.entries(K.direct_provider_headers))check(oldRows[name]&&encode(oldRows[name].ABI)===encode(ABI),"actual complete direct-callee provider ABI "+name);
  check(K.replacements.every(r=>r.after===K.body_map[r.name])&&Object.keys(K.body_map).length===12&&K.replacements[0].after.endsWith(K.replacements[0].before.slice(K.replacements[0].before.indexOf("block b4(")))&&same(U.identity(K.body_map.view),K.corrective_revision.unchanged_view_body),"complete original view fallback and fixed1118 body unchanged; exact twelve whole after bodies");
  const movedName=K.moves[0].name,rootOccurrences=[];
  for(const source of records)for(const text of source.raw.split("\n"))if(new RegExp("\\b"+movedName+"\\b").test(text))rootOccurrences.push({unit:source.name,text});
  check(rootOccurrences.length===2&&rootOccurrences.every(r=>r.unit==="main_callforward_3908_v1_50")&&rootOccurrences.filter(r=>r.text.startsWith("exports(")).length===1&&rootOccurrences.filter(r=>r.text.startsWith("fn "+movedName+"(")&&r.text.endsWith("entry(b0)")).length===1,"whole64 symbol/root audit has one exact exported entry and definition with no caller or hidden name reference");

  const bodies={...oldBodies},rows={...oldRows},changed=new Map(),additions=new Map();
  for(const r of K.replacements){
   check(oldBodies[r.name]===r.before&&same(U.identity(r.before),r.before_identity)&&same(U.identity(r.after),r.after_identity),"whole exact current replacement before and after "+r.name);
   let body=r.before;
   for(const e of r.edits){check(body.split(e.before).length===2,"unique forward edit "+r.name+"/"+e.label);body=body.replace(e.before,e.after);}
   check(body===r.after,"entire forward replacement "+r.name);
   for(const e of r.edits.slice().reverse()){check(body.split(e.after).length===2,"unique reverse edit "+r.name+"/"+e.label);body=body.replace(e.after,e.before);}
   check(body===r.before,"entire inverse replacement "+r.name);
   const p=T.parse("hia-asm.v1 hepta.hia.program.v8 component\n"+r.after,false);
   const declared={parameters:r.ABI.parameters,results:r.ABI.results,effects:r.ABI.effects.slice().sort()};
   check(p.rows.length===1&&p.rows[0].name===r.name&&encode(oldRows[r.name].ABI)===encode(declared)&&encode(p.rows[0].ABI)===encode(declared),"every original parsed canonical function ABI remains unchanged "+r.name);
   check(oldRows[r.name].unit===r.unit&&same(U.identity(records.find(q=>q.name===r.unit).raw),r.source_unit),"exact replacement bound to its complete original unit "+r.name);
   bodies[r.name]=r.after;rows[r.name]={...p.rows[0],unit:oldRows[r.name].unit};changed.set(r.name,r);
  }
  for(const r of K.additions){
   check(!oldRows[r.name]&&!additions.has(r.name)&&same(U.identity(r.body),r.identity),"new complete body and absent original name "+r.name);
   const p=T.parse("hia-asm.v1 hepta.hia.program.v8 component\n"+r.body,false);
   check(p.rows.length===1&&p.rows[0].name===r.name&&encode(p.rows[0].ABI)===encode(r.ABI),"complete new ABI "+r.name);
   check(P.original_physical_unit_order.includes(destinations[r.name])&&destinations[r.name]===r.unit&&destinations[r.name]!=="rng03"&&destinations[r.name]!=="owners","exact authored existing target unit "+r.name);
   bodies[r.name]=r.body;rows[r.name]={...p.rows[0],unit:destinations[r.name]};additions.set(r.name,r);
  }
  for(const r of moveRows){
   check(oldCore.includes(r.name)&&!changed.has(r.name)&&!additions.has(r.name),"only unchanged existing core bodies may move "+r.name);
   check(r.from_unit===oldRows[r.name].unit&&P.original_physical_unit_order.includes(r.to_unit)&&r.to_unit!=="rng03"&&r.to_unit!=="owners"&&r.from_unit!==r.to_unit,"exact existing source and destination units "+r.name);
   check(r.body===oldBodies[r.name]&&same(U.identity(r.body),r.identity)&&encode(r.ABI)===encode(oldRows[r.name].ABI),"entire moved body and original ABI unchanged "+r.name);
   rows[r.name]={...oldRows[r.name],unit:r.to_unit};moved.set(r.name,r);
  }
  check(Object.keys(destinations).length===added&&[...additions.keys()].every(n=>destinations[n]),"exact declared new placements");
  const callDelta=K.replacements.reduce((n,r)=>n+rows[r.name].calls.length-oldRows[r.name].calls.length,0)+K.additions.reduce((n,r)=>n+rows[r.name].calls.length,0);
  const currentUnits=[],unitResults=[],unitInverse=[],completeFunctionCorrespondence=[],currentRawByName={},actualCoreBodies={},ordinal=mathModulePosition;
  for(let i=0;i<records.length;i++){
   const q=records[i],old=oldUnits[i],oldNames=old.rows.filter(r=>!r.external).map(r=>r.name);
   const extra=[...additions.keys()].filter(n=>destinations[n]===q.name);
   const outgoing=moveRows.filter(r=>r.from_unit===q.name).map(r=>r.name),incoming=moveRows.filter(r=>r.to_unit===q.name).map(r=>r.name);
   let names=[...oldNames.filter(n=>!outgoing.includes(n)),...extra,...incoming];
   const expectedExports=[...old.exports.filter(n=>!outgoing.includes(n)),...extra,...incoming];
   const affected=extra.length>0||outgoing.length>0||incoming.length>0||oldNames.some(n=>changed.has(n));
   const isSupport=q.name==="rng03"||q.name==="owners";
   check(!isSupport||!affected,"both complete original support units unchanged "+q.name);
   let raw=q.raw;
   if(affected){
    const localNames=new Set(names),visiting=new Set(),finished=new Set(),ordered=[];
    function visitLocal(name){
     if(finished.has(name))return;
     check(!visiting.has(name),"acyclic complete local function dependencies "+q.name+"/"+name);
     visiting.add(name);
     for(const dependency of rows[name].calls)if(localNames.has(dependency))visitLocal(dependency);
     visiting.delete(name);finished.add(name);ordered.push(name);
    }
    for(const name of names)visitLocal(name);
    check(ordered.length===names.length&&new Set(ordered).size===names.length,"complete deterministic local definition population "+q.name);
    names=ordered;
    const local=new Set(names),imports=[...new Set(names.flatMap(n=>rows[n].calls).filter(n=>!local.has(n)))].sort();
    for(const name of imports){check(rows[name]&&ordinal[rows[name].unit]<ordinal[q.name],"actual earlier imported complete provider "+q.name+"/"+name);}
    raw=q.raw.slice(0,q.raw.indexOf("\n")+1)+"exports("+expectedExports.join(",")+")\n"
      +imports.map(n=>rows[n].header.replace(/entry\([^)]*\)\n$/,"external()\n")).join("")
      +names.map(n=>bodies[n]).join("");
   }
   const p=affected?T.parse(raw):old;
   if(affected){check(p.name===old.program_header,"new exact module header "+q.name);p.program_header=p.name;p.name=q.name;}
   const actual=p.rows.filter(r=>!r.external);
   check(encode(actual.map(r=>r.name))===encode(names),"all actual definitions follow deterministic dependency-first order with exact body homes "+q.name);
   check(encode(p.exports)===encode(expectedExports),"all original exports preserved globally and exact per-unit moves "+q.name);
   if(affected){
    const position=Object.fromEntries(actual.map((r,j)=>[r.name,j]));
    for(const r of actual)for(const dependency of r.calls)if(position[dependency]!==undefined)check(position[dependency]<position[r.name],"complete earlier local provider "+q.name+"/"+r.name+"/"+dependency);
   }
   for(const r of actual){
    const body=raw.slice(r.offset,r.end);
    const originalRow=old.rows.find(x=>!x.external&&x.name===r.name);
    const expectedRow=isSupport?originalRow:rows[r.name];
    const expectedBody=isSupport?q.raw.slice(originalRow.offset,originalRow.end):bodies[r.name];
    check(body===expectedBody&&same(U.identity(body),expectedRow.identity),"every complete actual body "+q.name+"/"+r.name);
    check(encode(r.ABI)===encode(expectedRow.ABI),"every complete actual ABI "+q.name+"/"+r.name);
    if(!isSupport){check(!actualCoreBodies[r.name],"one actual successor definition "+r.name);actualCoreBodies[r.name]={body,unit:q.name,identity:r.identity};}
    const originalGlobal=isSupport?originalRow:oldRows[r.name];
    completeFunctionCorrespondence.push({name:r.name,unit:q.name,before_unit:originalGlobal?(isSupport?q.name:originalGlobal.unit):null,before:originalGlobal?.identity??null,after:r.identity,before_ABI:originalGlobal?.ABI??null,ABI:r.ABI,placement:additions.has(r.name)?"NEW_EXPLICIT_PLACEMENT":moved.has(r.name)?"EXACT_DECLARED_WHOLE_BODY_MOVE":"ORIGINAL_UNIT",classification:additions.has(r.name)?"ADDED":changed.has(r.name)?"EXACT_REVERSIBLE_REPLACEMENT":"WHOLE_UNCHANGED"});
   }
   currentRawByName[q.name]=raw;
   const out={name:q.name,pin:U.identity(raw),before:U.identity(q.raw),whole_unchanged:raw===q.raw,definitions:actual.length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,all_calls:p.calls,external_calls:p.external_calls,exports:p.exports,complete_defined_function_order:names,complete_import_order:p.rows.filter(r=>r.external).map(r=>r.name)};
   capture("unit:"+q.name,raw);currentUnits.push(p);unitResults.push(out);
   // Whole unit inverse follows after every exact moved body is present.
  }
  for(let i=0;i<records.length;i++){
   const q=records[i],old=oldUnits[i],next=currentUnits[i],actualRaw=currentRawByName[q.name],oldNames=old.rows.filter(r=>!r.external).map(r=>r.name),out=unitResults[i],isSupport=q.name==="rng03"||q.name==="owners";
   let restored=q.raw.slice(0,old.first_body_offset);
   for(const n of oldNames){
    const actual=isSupport?next.rows.find(r=>!r.external&&r.name===n):actualCoreBodies[n];
    check(!!actual,"every original body has a whole actual successor location "+q.name+"/"+n);
    let body=isSupport?actualRaw.slice(actual.offset,actual.end):actual.body;
    const replacement=changed.get(n);
    if(replacement)for(const e of replacement.edits.slice().reverse()){check(body.split(e.after).length===2,"whole actual unit inverse literal "+q.name+"/"+n+"/"+e.label);body=body.replace(e.after,e.before);}
    restored+=body;
   }
   check(restored===q.raw,"entire original unit recovered from complete actual successor bodies "+q.name);
   unitInverse.push({name:q.name,before:out.before,after:out.pin,complete_original_envelope:q.raw.slice(0,old.first_body_offset),complete_old_definition_order:oldNames,complete_new_definition_order:out.complete_defined_function_order,removed_added_definitions:[...additions.keys()].filter(n=>destinations[n]===q.name),incoming_unchanged_moves:moveRows.filter(r=>r.to_unit===q.name),outgoing_unchanged_moves:moveRows.filter(r=>r.from_unit===q.name),complete_reverse_replacements:oldNames.filter(n=>changed.has(n)),entire_parent_reconstructed:true});
  }
  for(const r of moveRows)check(actualCoreBodies[r.name].unit===r.to_unit&&actualCoreBodies[r.name].body===r.body,"whole moved definition observed at its exact new location "+r.name);
  check(encode(records.filter(r=>r.raw!==r4RawByName[r.name]).map(r=>r.name))===encode(["main_callforward_3908_v1_33","main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_50","main_callforward_3908_v1_51","main_callforward_3908_v1_52","main_callforward_3908_v1_57"]),"only seven units differ from immutable scalar baseline; all57 other original units are identical");
  check(encode(unitResults.filter(r=>!r.whole_unchanged).map(r=>r.name).sort())===encode(["main_callforward_3908_v1_15","main_callforward_3908_v1_19","main_callforward_3908_v1_27","main_callforward_3908_v1_33","main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_50","main_callforward_3908_v1_51","main_callforward_3908_v1_52","main_callforward_3908_v1_57","main_callforward_3908_v1_61"]),"exact eleven cumulative changed units and all53 immutable scalar units unchanged");
  for(const p of K.protected_functions){
   const unit=currentUnits.find(q=>q.name===p.unit.name),row=unit.rows.find(r=>r.name===p.name);
   check(row&&same(U.identity(row.external?row.header:currentRawByName[p.unit.name].slice(row.offset,row.end)),p.body_identity),"complete protected declaration or definition retained "+p.name);
  }
  const before50=oldUnits.find(q=>q.name==="main_callforward_3908_v1_50"),after50=currentUnits.find(q=>q.name==="main_callforward_3908_v1_50");
  const oldImports=before50.rows.filter(r=>r.external).map(r=>r.name),newImports=after50.rows.filter(r=>r.external).map(r=>r.name);
  check(encode(newImports.filter(n=>!oldImports.includes(n)))===encode(["bind_alias","f64permview_valid_v1"])&&oldImports.every(n=>newImports.includes(n)),"exact two new complete imported provider declarations and all original imports retained");
  const before49=oldUnits.find(q=>q.name==="main_callforward_3908_v1_49"),after49=currentUnits.find(q=>q.name==="main_callforward_3908_v1_49");
  const before49Imports=before49.rows.filter(r=>r.external).map(r=>r.name),after49Imports=after49.rows.filter(r=>r.external).map(r=>r.name);
  check(encode(after49Imports.filter(n=>!before49Imports.includes(n)))===encode(["f64binaryad_multiply_tensor","f64permview_source_v1"])&&before49Imports.every(n=>after49Imports.includes(n))&&after49.rows.length===before49.rows.length+2&&after49.rows.length<=256,"unit49 has precisely two necessary earlier external declarations and retains the256 signature bound");
  check(rows.f64permview_source_v1.unit==="main_callforward_3908_v1_41"&&rows.mse_f64_v1_operand_valid.unit==="main_callforward_3908_v1_49","forward admission resolves both actual providers without a reverse dependency");
  const admissionChanged=fr.current_published_units.filter(pin=>!same(U.identity(historicalRawByName[pin.name]),pin)).map(pin=>pin.name);
  check(encode(admissionChanged)===encode(fr.changed_current_units)&&admissionChanged.length===2,"only unit33 and49 change from published Saved/Sub source");
  for(const r of fr.prior_five_corrective_bodies_preserved)check(same(U.identity(historicalBodies[r.name]),r.identity),"whole previous Saved/Sub correction preserved "+r.name);
  const jointNames=new Set(K.joint_revision.exact_replacement_names),jointEditRows={};
  for(const name of jointNames){
   const current=K.replacements.find(r=>r.name===name),previous=historicalK.replacements.find(r=>r.name===name);
   const edits=current.edits.slice(previous?previous.edits.length:0);
   let body=bodies[name];
   for(const e of edits.slice().reverse()){check(body.split(e.after).length===2,"unique actual joint before inverse "+name);body=body.replace(e.after,e.before);}
   check(body===historicalBodies[name],"whole actual joint before function restored "+name);
   jointEditRows[name]=edits;
  }
  const immediateUnitInverse=[];
  for(const q of J.currentRecords){
   const old=historicalParsed[q.name],next=currentUnits.find(r=>r.name===q.name),isSupport=q.name==="rng03"||q.name==="owners",names=old.rows.filter(r=>!r.external).map(r=>r.name);
   let restored=q.raw.slice(0,old.first_body_offset);
   for(const name of names){
    const supportRow=isSupport?next.rows.find(r=>!r.external&&r.name===name):null;
    let body=isSupport?currentRawByName[q.name].slice(supportRow.offset,supportRow.end):actualCoreBodies[name].body;
    for(const e of (jointEditRows[name]||[]).slice().reverse()){check(body.split(e.after).length===2,"complete immediate unit inverse literal "+q.name+"/"+name);body=body.replace(e.after,e.before);}
    restored+=body;
   }
   capture("immediate-unit-restored:"+q.name,restored);
   check(restored===q.raw,"whole current published unit restored from actual successor bodies "+q.name);
   immediateUnitInverse.push({name:q.name,before:old.identity,after:U.identity(currentRawByName[q.name]),complete_original_envelope:q.raw.slice(0,old.first_body_offset),complete_original_definition_order:names,complete_reverse_replacements:names.filter(n=>jointNames.has(n)),whole_parent_reconstructed:true});
  }
  const jointChanged=historicalS.complete_units.filter(pin=>!same(U.identity(r4RawByName[pin.name]),pin)).map(pin=>pin.name);
  check(encode(jointChanged)===encode(K.joint_revision.expected_changed_current_units)&&jointChanged.length===3,"only48/49/52 change from current published SOURCE;61 whole units unchanged");
  const currentOrder=historicalP.whole_current_aggregate_definition_order;
  check(encode(currentOrder)===encode(P.whole_current_aggregate_definition_order),"no aggregate definition count or order change");
  const immediateAggregatePrefix="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
  const immediateAggregateBefore=immediateAggregatePrefix+currentOrder.map(n=>historicalBodies[n]).join("");
  capture("complete-immediate-parent-aggregate",immediateAggregateBefore);
  check(same(U.identity(immediateAggregateBefore),historicalS.complete_source_identity),"whole current source reconstructed from complete physical units");
  const immediateAggregateInverse=immediateAggregatePrefix+currentOrder.map(n=>{
   let body=actualCoreBodies[n].body;
   for(const e of (jointEditRows[n]||[]).slice().reverse()){check(body.split(e.after).length===2,"whole immediate aggregate inverse fragment "+n);body=body.replace(e.after,e.before);}
   return body;
  }).join("");
  check(immediateAggregateInverse===immediateAggregateBefore,"entire new source inversely reconstructs exact current source bytes");
  capture("complete-immediate-unit-inverse",immediateUnitInverse);
  capture("pregraph-complete-unit-metrics",unitResults);
  const relocationNames=new Set(relocation.moves.map(x=>x.name)),relocationByName=Object.fromEntries(relocation.moves.map(x=>[x.name,x])),completeR4Inverse=[],normalizedModelUnits=[];
  let preservedCurrentBodies=0;
  for(const q of R.currentRecords){
   const before=r4ParsedByName[q.name],after=currentUnits.find(p=>p.name===q.name),supportUnit=q.name==="rng03"||q.name==="owners";
   let restored=q.raw.slice(0,before.first_body_offset);
   const oldNames=before.rows.filter(r=>!r.external).map(r=>r.name);
   for(const name of oldNames){
    const oldRow=before.rows.find(r=>!r.external&&r.name===name),oldBody=q.raw.slice(oldRow.offset,oldRow.end);
    const afterRow=supportUnit?after.rows.find(r=>!r.external&&r.name===name):rows[name];
    const body=supportUnit?currentRawByName[q.name].slice(afterRow.offset,afterRow.end):actualCoreBodies[name].body;
    check(body===oldBody&&encode(afterRow.ABI)===encode(oldRow.ABI),"every whole R4 function and ABI preserved "+q.name+"/"+name);preservedCurrentBodies++;
    if(!supportUnit)check(actualCoreBodies[name].unit===(relocationByName[name]?.to_unit??q.name),"exact current mathematical placement "+name);
    restored+=body;
   }
   check(restored===q.raw,"entire R4 unit inverse from complete actual successor bodies "+q.name);
   capture("r4-unit-restored:"+q.name,restored);
   const changedHere=currentRawByName[q.name]!==q.raw;
   completeR4Inverse.push({name:q.name,before:U.identity(q.raw),after:U.identity(currentRawByName[q.name]),whole_unchanged:!changedHere,whole_current_reconstructed:true,...(changedHere?{complete_original_envelope:q.raw.slice(0,before.first_body_offset),complete_original_definition_order:oldNames,incoming_moves:relocation.moves.filter(m=>m.to_unit===q.name).map(m=>m.name),outgoing_moves:relocation.moves.filter(m=>m.from_unit===q.name).map(m=>m.name)}:{})});
  }
  check(preservedCurrentBodies===4033,"all4033 complete current functions preserved");
  const mathChanged=completeR4Inverse.filter(x=>!x.whole_unchanged).map(x=>x.name).sort();
  check(encode(mathChanged)===encode(relocationRevision.expected_changed_current_units)&&mathChanged.length===4,"only15/19/27/61 differ from R4 and all60 other units are identical");
  for(const name of mathChanged){
   const model=modelUnits[name],actual=currentUnits.find(p=>p.name===name),modelDefs=model.parsed.rows.filter(r=>!r.external),actualDefs=actual.rows.filter(r=>!r.external);
   check(modelDefs.length===actualDefs.length&&encode(model.parsed.exports)===encode(actual.exports)&&encode(model.parsed.rows.filter(r=>r.external).map(r=>r.header))===encode(actual.rows.filter(r=>r.external).map(r=>r.header)),"complete authored candidate envelope and population preserved "+name);
   for(const row of modelDefs){const observed=actualDefs.find(r=>r.name===row.name);check(observed&&model.raw.slice(row.offset,row.end)===currentRawByName[name].slice(observed.offset,observed.end),"complete authored candidate body preserved "+name+"/"+row.name);}
   normalizedModelUnits.push({name,model:model.pin,formal:U.identity(currentRawByName[name]),whole_equal:model.raw===currentRawByName[name],complete_model_definition_order:modelDefs.map(r=>r.name),complete_formal_definition_order:actualDefs.map(r=>r.name),reason:"Original complete composer dependency-first ordering for every affected unit; no function-body edit"});
  }
  const r4Global={},formalGlobal={},r4Own={},formalOwn={};
  for(const p of r4Parsed){r4Own[p.name]=Object.fromEntries(p.rows.filter(r=>!r.external).map(r=>[r.name,r]));for(const name of p.exports){check(!r4Global[name],"one current global provider "+name);r4Global[name]={unit:p.name,row:r4Own[p.name][name]};}}
  for(const p of currentUnits){formalOwn[p.name]=Object.fromEntries(p.rows.filter(r=>!r.external).map(r=>[r.name,r]));for(const name of p.exports){check(!formalGlobal[name],"one formal global provider "+name);formalGlobal[name]={unit:p.name,row:formalOwn[p.name][name]};}}
  let preservedActualCallTargets=0;
  for(const p of r4Parsed)for(const row of p.rows.filter(r=>!r.external)){
   const targetHome=p.name==="rng03"||p.name==="owners"?p.name:actualCoreBodies[row.name].unit,newRow=formalOwn[targetHome][row.name];
   check(newRow&&encode(newRow.calls)===encode(row.calls),"entire ordered call instruction list preserved "+p.name+"/"+row.name);
   for(const name of row.calls){
    const oldTarget=r4Own[p.name][name]?{unit:p.name,row:r4Own[p.name][name]}:r4Global[name],newTarget=formalOwn[targetHome][name]?{unit:targetHome,row:formalOwn[targetHome][name]}:formalGlobal[name];
    if(!oldTarget||!newTarget||oldTarget.row.name!==newTarget.row.name||!same(oldTarget.row.identity,newTarget.row.identity)||encode(oldTarget.row.ABI)!==encode(newTarget.row.ABI))throw Error("actual R4 call target changed "+p.name+"/"+row.name+"/"+name);
    const oldBody=r4RawByName[oldTarget.unit].slice(oldTarget.row.offset,oldTarget.row.end),newBody=currentRawByName[newTarget.unit].slice(newTarget.row.offset,newTarget.row.end);
    if(oldBody!==newBody)throw Error("whole R4 callee body changed "+p.name+"/"+row.name+"/"+name);
    preservedActualCallTargets++;
   }
  }
  check(preservedActualCallTargets===45255,"all45255 actual current call targets and entire callee bodies preserved");
  const currentAggregate="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+r4Plan.whole_current_aggregate_definition_order.map(n=>r4CoreBodies[n]).join("");
  const relocatedAggregate="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+r4Plan.whole_current_aggregate_definition_order.map(n=>actualCoreBodies[n].body).join("");
  check(currentAggregate===relocatedAggregate&&same(U.identity(currentAggregate),r4Source.complete_source_identity),"entire R4 aggregate remains byte-identical after pure whole-body moves");
  capture("complete-R4-unit-inverse",completeR4Inverse);capture("complete-model-candidate-order-normalization",normalizedModelUnits);capture("complete-R4-aggregate-inverse",currentAggregate);

  const parentGraph=T.graph(oldUnits);capture("complete-original-parent-graph",parentGraph);
  check(parentGraph.all_calls===C.complete_counts.all_calls&&parentGraph.external_calls===C.complete_counts.external_calls,"complete actual parent graph joined to contract");
  const r4Graph=T.graph(r4Parsed);capture("complete-R4-parent-graph",r4Graph);
  check(r4Graph.all_calls===r4Source.complete_counts.all_calls&&r4Graph.external_calls===r4Source.complete_counts.external_calls&&r4Graph.all_calls===45255&&r4Graph.external_calls===32570,"complete actual current R4 graph");
  const main=T.graph(currentUnits);capture("complete-main-graph",main);
  check(main.all_calls===45255&&main.external_calls===31700&&r4Graph.external_calls-main.external_calls===870,"actual full relocation graph preserves all calls and removes870 external sites");
  for(const [name,deps] of Object.entries(main.complete_module_dependencies))for(const dependency of deps)check(mathModulePosition[dependency]<mathModulePosition[name],"actual complete graph proves declared earlier module provider "+name+"/"+dependency);
  const originalProbe=T.parse(probeRaw);
  check(originalProbe.name==="tensor_generator_owners01"&&same(U.identity(probeRaw),C.owners_probe_storage),"entire unchanged qualification Owner probe");
  originalProbe.program_header=originalProbe.name;originalProbe.name="owners";
  const probeUnits=currentUnits.map(r=>r.name==="owners"?originalProbe:r),probe=T.graph(probeUnits);
  capture("complete-probe-graph",probe);
  check(probe.all_calls===45263&&probe.external_calls===31707,"actual complete original Owner probe with exact pure relocation calls");
  check(main.complete_core_definitions.length===newCore&&probe.complete_core_definitions.length===newCore,"complete main and probe successor core definitions");
  check(main.complete_units.reduce((n,r)=>n+r.functions,0)===newNative,"complete successor native definitions");
  check(currentUnits.reduce((n,r)=>n+r.exports.length,0)===newExports,"all unchanged and declared-added exports");
  check(encode(oldUnits.flatMap(r=>r.exports).sort())===encode(currentUnits.flatMap(r=>r.exports).sort()),"complete original exported symbol population survives the one exact placement move");
  check(main.all_calls===parentGraph.all_calls+callDelta,"all actual call sites equal exact whole-body delta");
  check(probe.all_calls-main.all_calls===8&&probe.external_calls-main.external_calls===7,"exact original qualification probe extra-call population");
  check(main.external_calls<32768&&probe.external_calls<32768,"both original strict external-call bounds");
  for(const p of probeUnits)check(p.identity.bytes<=1048576&&p.rows.length<=256&&p.rows.filter(r=>!r.external).length<=256&&p.blocks<=2560&&p.instructions<=8192&&p.rows.filter(r=>!r.external).every(r=>r.blocks<=256),"all original actual SOURCE compiler bounds including probe "+p.name);
  const oldOrder=P.whole_current_aggregate_definition_order;
  check(oldOrder.length===parentCore&&new Set(oldOrder).size===parentCore&&oldOrder.every(n=>oldCore.includes(n)),"complete original4005 aggregate order");
  const prefix="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
  const oldAggregate=prefix+oldOrder.map(n=>oldBodies[n]).join("");
  check(same(U.identity(oldAggregate),C.source),"entire4005 aggregate reconstructed from actual original units");
  const order=[...oldOrder,...additions.keys()],aggregate=prefix+order.map(n=>bodies[n]).join("");
  const completeCore=new Set(order),globalVisiting=new Set(),globalFinished=new Set(),topological=[];
  function visitCore(name){
   if(globalFinished.has(name))return;
   check(!globalVisiting.has(name),"complete acyclic core function graph "+name);
   globalVisiting.add(name);
   for(const dependency of rows[name].calls)if(completeCore.has(dependency))visitCore(dependency);
   globalVisiting.delete(name);globalFinished.add(name);topological.push(name);
  }
  for(const name of order)visitCore(name);
  check(topological.length===newCore&&new Set(topological).size===newCore,"entire deterministic topological function population");
  const a=T.parse(aggregate,false);
  check(a.rows.length===newCore&&a.calls===main.all_calls-105,"entire successor aggregate and original support105-call relation");
  const restoredAggregate=prefix+oldOrder.map(n=>{
   let body=aggregate.slice(a.rows.find(r=>r.name===n).offset,a.rows.find(r=>r.name===n).end);
   if(changed.has(n))for(const e of changed.get(n).edits.slice().reverse())body=body.replace(e.after,e.before);
   return body;
  }).join("");
  check(restoredAggregate===oldAggregate,"entire actual aggregate inverse back to4005");
  const immediateViewAggregate=prefix+oldOrder.map(n=>n==="view"?bodies[n]:oldBodies[n]).join("");
  check(same(U.identity(immediateViewAggregate),K.corrective_revision.current_published_source),"complete immediate published view44 aggregate independently reconstructed");
  const correctiveRestored=prefix+oldOrder.map(n=>{
   const r=historicalK.replacements.find(r=>r.name===n&&(correctiveNames.includes(n)||admissionNames.includes(n)));
   let body=historicalBodies[n];
   if(r)for(const e of r.edits.slice().reverse()){check(body.split(e.after).length===2,"unique immediate corrective inverse "+n);body=body.replace(e.after,e.before);}
   return body;
  }).join("");
  check(correctiveRestored===immediateViewAggregate,"entire corrective aggregate inverse back to actual published view44");
  for(const pin of K.corrective_revision.unchanged_current_view_units)check(same(U.identity(currentRawByName[pin.name]),pin),"whole current view unit unchanged "+pin.name);
  check(K.corrective_revision.unchanged_current_view_units.length===2&&encode(K.corrective_revision.changed_current_units)===encode(["main_callforward_3908_v1_48","main_callforward_3908_v1_52","main_callforward_3908_v1_57"]),"exact three current units change with no new move");
  const publishedSavedSubAggregate=prefix+oldOrder.map(n=>{
   let body=historicalBodies[n];const r=historicalK.replacements.find(r=>r.name===n&&admissionNames.includes(n));
   if(r)for(const e of r.edits.slice().reverse()){check(body.split(e.after).length===2,"complete immediate admission inverse "+n);body=body.replace(e.after,e.before);}
   return body;
  }).join("");
  check(same(U.identity(publishedSavedSubAggregate),fr.current_published_source),"entire final aggregate reverses to published Saved/Sub source");
  const classes=Object.fromEntries(["WHOLE_UNCHANGED","EXACT_REVERSIBLE_REPLACEMENT","ADDED"].map(kind=>[kind,completeFunctionCorrespondence.filter(r=>r.classification===kind).length]));
  check(classes.WHOLE_UNCHANGED===parentNative-replacements&&classes.EXACT_REVERSIBLE_REPLACEMENT===replacements&&classes.ADDED===added,"entire exact unchanged/replaced/added function partition");
  capture("complete-aggregate",aggregate);
  capture("complete-unit-inverse",unitInverse);
  capture("complete-function-correspondence",completeFunctionCorrespondence);
  const result={schema:"heptatorch.current4005.pure-math-six-move-source-composition.v1",status:"PASS_COMPLETE_SUCCESSOR_SOURCE_IMAGE",checks:checks.length,complete_checks:checks,
    parent_source:C.source,source:U.identity(aggregate),parent_source_contract:U.identity(encode(C)),component:U.identity(encode(K)),
    core_functions:newCore,native_definitions:newNative,global_exports:newExports,objects:64,
    parent_core_functions:parentCore,parent_native_definitions:parentNative,exact_call_delta:callDelta,
    main:{all_calls:main.all_calls,external_calls:main.external_calls,complete_graph:U.identity(encode(main))},
    probe:{all_calls:probe.all_calls,external_calls:probe.external_calls,complete_graph:U.identity(encode(probe)),unchanged_owner_probe:U.identity(probeRaw)},
    complete_units:unitResults,whole_unchanged_units:unitResults.filter(r=>r.whole_unchanged).length,
    changed_units:unitResults.filter(r=>!r.whole_unchanged).map(r=>r.name),old_function_moves:moveRows.length,complete_function_moves:moveRows,new_placements:destinations,
    complete_function_correspondence:U.identity(encode(completeFunctionCorrespondence)),function_classes:classes,
    historical_corrective_parent:K.corrective_revision.current_published_source,complete_corrective_parent_inverse:true,historical_corrective_changed_units:["main_callforward_3908_v1_33","main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_52","main_callforward_3908_v1_57"],historical_corrective_replacements:[...correctiveNames,...admissionNames],historical_corrective_new_moves:0,historical_corrective_whole_unchanged_units:59,
    historical_admission_parent:fr.current_published_source,complete_admission_parent_inverse:true,historical_admission_changed_units:admissionChanged,historical_admission_replacements:admissionNames,historical_admission_new_moves:0,historical_admission_whole_unchanged_units:62,
    immediate_parent:historicalS.complete_source_identity,complete_immediate_parent_inverse:true,immediate_changed_units:jointChanged,immediate_whole_unchanged_units:64-jointChanged.length,immediate_replacements:[...jointNames],immediate_exact_edits:Object.values(jointEditRows).reduce((n,a)=>n+a.length,0),immediate_new_moves:K.joint_revision.new_moves,complete_immediate_unit_inverse:U.identity(encode(immediateUnitInverse)),
    cumulative_inverse_census:{...jointDerivation.cumulative_inverse_census,moves:moveRows.length},placement_derivation_checks:jointDerivation.checks,
    pure_math_parent:r4Source.complete_source_identity,pure_math_parent_contract:U.identity(R.source_raw),pure_math_authored_component:U.identity(R.component_raw),pure_math_complete_parent_inverse:true,pure_math_changed_units:mathChanged,pure_math_whole_unchanged_units:60,pure_math_whole_body_moves:6,pure_math_body_edits:0,pure_math_current_call_targets_preserved:preservedActualCallTargets,pure_math_module_order:mathModuleOrder,pure_math_complete_unit_inverse:U.identity(encode(completeR4Inverse)),pure_math_model_order_normalization:U.identity(encode(normalizedModelUnits)),
    complete_unit_inverse:U.identity(encode(unitInverse)),complete_parent_aggregate_inverse:true,
    complete_aggregate_definition_order:order,complete_topological_function_order:topological,affected_local_definitions_dependency_first:true,original_all_source_and_compiler_caps_preserved:true,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,actual_ELF_and_stack_qualified:false,formal_acceptance_increment:0};
  capture("complete-original-result",result);
  return result;
 }
 return Object.freeze({compose});
}
