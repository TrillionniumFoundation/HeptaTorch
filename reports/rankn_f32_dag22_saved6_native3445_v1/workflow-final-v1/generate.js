return function buildSaved6ApplicationWorkflow(input,U){
"use strict";
const id=U.identity,clone=x=>JSON.parse(JSON.stringify(x)),need=(v,m)=>{if(!v)throw Error(m)};
const canonical=v=>Array.isArray(v)?"["+v.map(canonical).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}":JSON.stringify(v);
const eq=(a,b)=>canonical(a)===canonical(b),ledger=[];
need(input.gate_publication_commit==="9032108337b80ec7e4123495d5a5622302b643a2","exact reviewed published current gate, no unknown future commit");
need(eq(id(input.gate_workflow),input.gate_workflow_identity)&&eq(id(input.old_application_workflow),input.old_application_workflow_identity),"both complete immutable workflow parents");
let contractRaw=input.provisional_contract;
function edit(raw,before,after,label,count=1){
 const at=[];for(let p=raw.indexOf(before);p!==-1;p=raw.indexOf(before,p+before.length))at.push(p);
 need(before&&after&&before!==after&&at.length===count,label+":exact context "+at.length);
 const result=raw.split(before).join(after);need(result.split(after).join(before)===raw,label+":whole global inverse");
 let coordinate=result,delta=0;const target=at.map(x=>{const p=x+delta;delta+=after.length-before.length;return p});
 for(const p of [...target].reverse()){need(coordinate.slice(p,p+after.length)===after,label+":coordinate span");coordinate=coordinate.slice(0,p)+before+coordinate.slice(p+after.length)}
 need(coordinate===raw,label+":whole coordinate inverse");
 ledger.push({label,before,after,count,source_offsets:at,target_offsets:target,before_whole:id(raw),after_whole:id(result),whole_global_inverse:true,whole_coordinate_inverse:true});
 return result;
}
contractRaw=edit(contractRaw,'"publication_commit": null','"publication_commit": "'+input.gate_publication_commit+'"',"native_gate.publication_commit only");
contractRaw=edit(contractRaw,'"publication_pending": true','"publication_pending": false',"native gate published state only");
contractRaw=edit(contractRaw,'"native_gate_publication": null','"native_gate_publication": "'+input.gate_publication_commit+'"',"shared gate publication only");
const contract=JSON.parse(contractRaw),priorContract=JSON.parse(input.provisional_contract),gate=JSON.parse(input.gate_workflow),old=JSON.parse(input.old_application_workflow),g=gate.jobs.native,o=old.jobs.native;
need(g.steps.length===13&&o.steps.length===21&&g["timeout-minutes"]===o["timeout-minutes"]&&g["timeout-minutes"]===360,"complete original13 native and21 application workflow parents and outer budget");
need(contract.native_gate.units===63&&contract.native_gate.compiler_linker_children===128&&contract.native_gate.cold_builds===2&&contract.planned_population.native_processes===44
 &&contract.source.bytes===11342766&&contract.source_functions===3445&&contract.required_Owner.bytes===26483&&contract.qualification==="HOLD","complete new source, Owner, native and application populations");
let restored=clone(contract);restored.native_gate.publication_commit=null;restored.native_gate.publication_pending=true;restored.shared_cold_execution.native_gate_publication=null;
need(eq(restored,priorContract),"exact three-field contract amendment only");
const ns=contract.dedicated_namespace,wf=contract.application_workflow_path;
need(ns==="tests/rankn_f32_dag22_saved6_native3445_v1"&&wf===".github/workflows/hia-saved6-prefix3445-native22.yml","isolated new application namespace/workflow");

const originalNS="tests/rankn_f32_dag22_bool_ordinary57_native3435_v1";
const nativeRoot="$"+"{{ runner.temp }}/hia-saved6-prefix3445-native";
const appRoot="$"+"{{ runner.temp }}/hia-saved6-prefix3445-native22";
const appEnv={SAVED6_PREFIX3445_NATIVE22_ROOT:appRoot,SAVED6_PREFIX3445_NATIVE22_PRIVATE:appRoot+"-private",SAVED6_PREFIX3445_NATIVE22_ARTIFACT:appRoot+"-artifact",SAVED6_PREFIX3445_NATIVE_ROOT:nativeRoot};
const tokens=[
 [originalNS,ns],
 ["BOOL_ORDINARY57_3435_NATIVE22","SAVED6_PREFIX3445_NATIVE22"],
 ["BOOL_ORDINARY57_3435_ROOT","SAVED6_PREFIX3445_NATIVE_ROOT"],
 ["hia-bool-ordinary57-3435-native22","hia-saved6-prefix3445-native22"],
 ["bool_ordinary57_native22","saved6_native22"],
 ["bool-ordinary57-native22","saved6-native22"],
 ["heptatorch.bool-ordinary57-3435-affinity","heptatorch.saved6-prefix3445"],
 ["actual_combined3435_gate","actual_saved6_3445_gate"]
];
const stepRecords=[];
function appStep(index,name,extraEdits=[]){
 const original=JSON.stringify(o.steps[index]);let raw=original;
 const start=ledger.length;
 for(const [before,after] of tokens){const n=raw.split(before).length-1;if(n)raw=edit(raw,before,after,"app step "+index+" routing "+before,n);}
 let step=JSON.parse(raw);
 if(step.env&&index!==20){raw=edit(raw,JSON.stringify(step.env),JSON.stringify(appEnv),"app step "+index+" exact isolated roots");step=JSON.parse(raw);}
 if(step.name!==name){raw=edit(raw,JSON.stringify(step.name),JSON.stringify(name),"app step "+index+" explicit current scope name");step=JSON.parse(raw);}
 for(const change of extraEdits){raw=edit(raw,change.before,change.after,"app step "+index+" "+change.label,change.count??1);step=JSON.parse(raw);}
 if(index===5){
  const match=step.run.match(/^expected = (\{[^\n]*\})$/m);need(match,"complete original application expected-source row");
  const oldExpected=JSON.parse(match[1]),keys=Object.keys(oldExpected),shared=keys.filter(x=>!x.startsWith(ns+"/"));
  need(shared.length===1&&shared[0]==="tools/current_runtime/current_f32_small_reduce_validation_v1/common.py","single unchanged shared source dependency");
  const wanted={};
  for(const row of input.provisional_roster.files){
   need(row.path===ns+"/"+row.name&&Number.isSafeInteger(row.bytes)&&/^[a-f0-9]{64}$/.test(row.sha256),"complete29 source roster");
   wanted[row.path]=row.name==="contract.json"?id(contractRaw):{bytes:row.bytes,sha256:row.sha256};
  }
  wanted[shared[0]]=oldExpected[shared[0]];
  need(Object.keys(wanted).length===30&&input.provisional_roster.files.length===29,"all29 whole application inputs plus unchanged shared common");
  raw=edit(raw,JSON.stringify("expected = "+match[1]).slice(1,-1),JSON.stringify("expected = "+JSON.stringify(wanted)).slice(1,-1),"all30 current source pins only");
  step=JSON.parse(raw);
 }
 if(index===7){
  const before=JSON.stringify('{"bytes":11616,"sha256":"9060ddc9d4b4556bc2217dab52ae56b2f59ce71294bdb56670a9ee20db9a0dc3"}').slice(1,-1);
  const after=JSON.stringify(JSON.stringify(contract.local_inputs["common.py"])).slice(1,-1);
  raw=edit(raw,before,after,"source supervisor exact current common.py identity");step=JSON.parse(raw);
 }
 if(index===13){raw=edit(raw,"steps.affinity_cold.outcome","steps.saved6_affinity_cold.outcome","same-workflow cold success condition");step=JSON.parse(raw);}
 let reversed=raw;
 for(const change of ledger.slice(start).reverse()){
  need(eq(id(reversed),change.after_whole),"step inverse current whole identity");
  reversed=reversed.split(change.after).join(change.before);
  need(eq(id(reversed),change.before_whole),"step inverse previous whole identity");
 }
 need(reversed===original,"complete original application step "+index+" restored byte-for-byte");
 stepRecords.push({original_step:index,original_complete:o.steps[index],candidate_complete:step,ledger_start:start,ledger_end:ledger.length,original_serialized_identity:id(original),candidate_serialized_identity:id(raw),complete_inverse:true});
 return step;
}

const app={
 3:clone(o.steps[3]),
 5:appStep(5,"Verify all complete current22 Saved6 application inputs and original custody sources"),
 6:appStep(6,"Stage all17 fixed reference inputs and the complete current22 Saved6 application"),
 7:appStep(7,"Execute complete source and Owner inverses under original900-second source supervision"),
 13:appStep(13,"Execute all22 recipes with explicit Saved6 prefix semantics on both actual new images and fixed Torch"),
 18:appStep(18,"Archive all22 actual Saved6 application trajectories and complete failures"),
 19:appStep(19,"Upload complete current22 Saved6 application evidence"),
 20:appStep(20,"Record official complete current22 Saved6 application artifact identity")
};
const native=clone(g.steps);
const checkoutPrior=JSON.stringify(native[0]);
native[0].name="Checkout complete Saved6 native gate and all22 explicit prefix-semantics application sources";
const additions=["/"+ns,"/"+wf,"/tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"];
for(const path of additions){need(!native[0].with["sparse-checkout"].split("\n").includes(path),"unique additional sparse path");native[0].with["sparse-checkout"]+=path+"\n";}
const coldPrior=JSON.stringify(native[8]);need(native[8].id===undefined,"native cold originally had no id");
native[8].id="saved6_affinity_cold";
const steps=[native[0],native[1],native[2],app[3],native[3],app[5],app[6],app[7],native[4],native[5],native[6],native[7],native[8],app[13],native[9],native[10],native[11],native[12],app[18],app[19],app[20]];
const result=clone(gate);
result.name="Saved6 prefix3445 dual-cold native build and complete22 actual matmul Torch comparison";
result.on.push.paths=[ns+"/**",contract.native_gate.namespace+"/**","tools/current_runtime/saved6_prefix_partition3445_v1/**","tools/current_runtime/saved6_prefix_commit_v1/**",wf];
result.concurrency.group="hia-saved6-prefix3445-native22-"+"$"+"{{ github.ref }}";
result.jobs.native.steps=steps;
need(steps.length===21&&result.jobs.native.env===undefined&&result.env===undefined,"exact21 steps with permitted step-local runner.temp env only");
need(!JSON.stringify(result).includes("continue-on-error"),"actual application failure is never masked");
need(steps[13].if==="always() && steps.saved6_affinity_cold.outcome == 'success' && steps.saved6_native22_source.outcome == 'success'","actual same-workflow source and cold success gate");
for(const i of [14,15,16,17,18,19,20])need(steps[i].if==="always()","every original custody/archive/upload/identity is always");
const nativeMap=[0,1,2,4,8,9,10,11,12,14,15,16,17],nativeRestored=nativeMap.map(i=>clone(steps[i]));
nativeRestored[0].name=g.steps[0].name;
for(const path of [...additions].reverse()){need(nativeRestored[0].with["sparse-checkout"].endsWith(path+"\n"),"exact final sparse insertion inverse");nativeRestored[0].with["sparse-checkout"]=nativeRestored[0].with["sparse-checkout"].slice(0,-path.length-1);}
delete nativeRestored[8].id;
need(eq(nativeRestored,g.steps)&&JSON.stringify(nativeRestored[0])===checkoutPrior&&JSON.stringify(nativeRestored[8])===coldPrior,"whole13 native step projection inverse");
const restoredGate=clone(gate);restoredGate.jobs.native.steps=nativeRestored;
need(JSON.stringify(restoredGate,null,2)+"\n"===input.gate_workflow,"whole native workflow exact UTF8 parent reconstruction");
const restoredOld=clone(old);
for(const record of stepRecords){let raw=JSON.stringify(record.candidate_complete);for(const change of ledger.slice(record.ledger_start,record.ledger_end).reverse())raw=raw.split(change.after).join(change.before);restoredOld.jobs.native.steps[record.original_step]=JSON.parse(raw);}
restoredOld.jobs.native.steps[3]=clone(steps[3]);
need(JSON.stringify(restoredOld,null,2)+"\n"===input.old_application_workflow,"complete original application workflow with seven derived steps inverse and exact reference checkout");
const raw=JSON.stringify(result,null,2)+"\n";
return {
 schema:"heptatorch.saved6-prefix3445.complete22-published-workflow-derivation.v1",
 files:{[ns+"/contract.json"]:contractRaw,[wf]:raw},
 complete_workflow:result,complete_final_contract:contract,
 complete_ledger:ledger,complete_application_step_derivations:stepRecords,
 complete_native_step_projection:{candidate_indices:nativeMap,original_indices:[0,1,2,3,4,5,6,7,8,9,10,11,12],sparse_additions:additions,only_native_step_metadata_changes:[{index:0,original_complete:g.steps[0],candidate_complete:native[0]},{index:8,original_complete:g.steps[8],candidate_complete:native[8]}],whole_native_parent_inverse:true},
 complete_parent_identities:{native:id(input.gate_workflow),application:id(input.old_application_workflow),provisional_contract:id(input.provisional_contract)},
 complete_file_identities:{contract:id(contractRaw),workflow:id(raw)},
 complete_scope:{source_review_only:true,gate_publication_commit:input.gate_publication_commit,gate_previous_run_receipts_reused:false,native_contract_and_all_native_source_bytes_unchanged:true,application_code_and_fixtures_unchanged:true,contract_fields_changed:3,old_native_workflow_unchanged:true,old_application_workflow_unchanged:true,other28_application_files_unchanged:true,application_cases:22,semantic_negatives:29,Saved6_prefix_cases:[13,21],native_processes_planned:44,reference_trajectories_planned:22,reference_processes_planned:1,compiler_linker_children_planned:128,actual_native_image_unbound_until_fresh_cold:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,workflow_dispatched:false,qualification:"HOLD"}
};
};
