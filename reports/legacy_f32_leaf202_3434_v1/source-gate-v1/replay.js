async function replayLegacy3434SourcePublication(packet, readBlob, wholeSource=false) {
 const prefix="reports/legacy_f32_leaf202_3434_v1/source-gate-v1/",files={};
 for(const row of packet.complete_files){if(Object.hasOwn(files,row.path))throw Error("duplicate complete source role");files[row.path]=row.content;}
 const input=JSON.parse(files[prefix+"replay-inputs.json"]),identity=new Function(input.complete_identity_utility)().identity,H=new Function("return ("+input.complete_edit_helper+")")()(identity);
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pretty=x=>JSON.stringify(x,null,2)+"\n",receipts=[],cache=new Map();
 function verify(raw,pin,label){const actual=identity(raw);if(!same(actual,{bytes:pin.bytes,sha256:pin.sha256}))throw Error("complete source publication pin "+label);}
 for(const row of packet.complete_files)verify(row.content,row,row.path);
 async function fetch(pin,label){
  if(cache.has(pin.blob))return cache.get(pin.blob);
  const raw=await readBlob(pin.blob);if(typeof raw!=="string")throw Error("whole text input "+label);verify(raw,pin,label);cache.set(pin.blob,raw);receipts.push({label,...pin,complete_bytes_read:true});return raw;
 }
 const old=JSON.parse(await fetch(input.fixed_inputs.old_source_gate,"entire original c5bc gate"));
 const candidate=JSON.parse(await fetch(input.fixed_inputs.candidate,"complete original candidate definition packet"));
 const index=JSON.parse(await fetch(input.fixed_inputs.source_index,"complete fixed3434 source index"));
 const composition=JSON.parse(await fetch(input.fixed_inputs.composition,"complete original source composition"));
 const custody=JSON.parse(await fetch(input.partition_custody,"complete hosted whole-source partition custody"));
 const oldFiles=Object.fromEntries(old.complete_files.map(r=>[r.path,r.content])),oldNS=old.complete_source_config.namespace,oldPrefix="reports/rankn_f32_dag3424_v1/source-gate-single-owner-v1/";
 const originalInput=JSON.parse(oldFiles[oldPrefix+"replay-inputs.json"]),plannerInput=JSON.parse(oldFiles[oldPrefix+"planner-inputs.json"]);
 const ns=packet.namespace,planRaw=files[ns+"/complete-plan.json"],graftRaw=files[ns+"/source-graft.json"],reportRaw=files[prefix+"whole-source-partition-review.json"];
 for(const[role,raw]of [["complete-plan",planRaw],["source-graft",graftRaw],["whole-source-and-partition-report",reportRaw]]){
  const pin=custody.complete_outputs.find(r=>r.role===role);if(!pin)throw Error("complete partition role");verify(raw,pin,role);
 }
 let prepared={plan:JSON.parse(planRaw),plan_raw:planRaw,graft:JSON.parse(graftRaw),graft_raw:graftRaw,report:JSON.parse(reportRaw),report_raw:reportRaw,
  planner_derivation:custody.complete_planner_derivation,census_probe_derivation:custody.complete_census_probe_derivation,required_original_offsets:custody.complete_required_original_offsets,required_compiled_functions:custody.complete_required_compiled_functions};
 if(wholeSource){
  const raws=[];for(const row of index.parts)raws.push(await fetch(row,"entire candidate source part"+row.part));
  const source=raws.join("");verify(source,index.source,"complete3434 literal aggregate");
  prepared=new Function(custody.complete_source_preparer+"\nreturn prepareLegacy3434WholeSource;")()(source,candidate,index,composition,originalInput,plannerInput,oldFiles[oldNS+"/plan.js"],
   {census:custody.complete_census_deriver,planner:custody.complete_planner_deriver},identity,H);
  if(prepared.plan_raw!==planRaw||prepared.graft_raw!==graftRaw||prepared.report_raw!==reportRaw)throw Error("entire newly replayed partition source and result differ");
 }
 const typed=new Function(input.complete_typed_preparer+"\nreturn prepareLegacy3434Typed;")()(originalInput,candidate,identity,H);
 const built=new Function(files[prefix+"derive-source-gate.js"]+"\nreturn buildLegacy3434SourceGate;")()(old,prepared,index,input.source_publication_commit,
  {composer:input.complete_composer_deriver,checker:input.complete_checker_deriver,custody:input.complete_candidate_custody_function,typed_report:typed.report},identity,H);
 if(!same(Object.keys(built.files),packet.source_file_paths))throw Error("complete actual source production population");
 for(const path of packet.source_file_paths)if(files[path]!==built.files[path])throw Error("whole generated production source differs "+path);
 const actualDerivations={schema:"heptatorch.legacy3434.complete-source-gate-derivations.v1",complete_composer_derivation:built.complete_composer_derivation,complete_checker_derivation:built.complete_checker_derivation,complete_typed_derivation:built.complete_typed_derivation,complete_file_derivations:built.complete_file_derivations,complete_workflow_derivation:built.complete_workflow_derivation};
 if(pretty(actualDerivations)!==files[prefix+"complete-derivations.json"])throw Error("whole complete program derivations differ");
 const reviewed=new Function(files[prefix+"review-source-gate.js"]+"\nreturn reviewLegacy3434SourceGate;")()(old,prepared,built,identity,H),raw=pretty(reviewed);
 if(raw!==files[prefix+"review-source-gate.json"])throw Error("entire303-check source review differs");
 return{status:"PASS_COMPLETE_LEGACY3434_SOURCE_COMPONENT_REPLAY_ONLY",whole_source_replayed_in_this_call:!!wholeSource,source:index.source,source_publication:input.source_publication_commit,
  entire11_production_files_equal:true,complete_all_program_derivations_equal:true,complete_review_equal:true,review:identity(raw),
  source_plan:identity(planRaw),whole_source_partition_review:identity(reportRaw),complete_read_inputs:receipts,
  native_gate_inputs:{config:built.config,files:built.files,required_compiled_functions:built.required_compiled_functions},
  Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}