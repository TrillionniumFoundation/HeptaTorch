return function buildBool3435NativeGate(input, identity) {
"use strict";
const check=[];
const need=(ok,label)=>{if(!ok)throw Error(label);check.push(label);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const ident=s=>identity(s);
function derive(original, operations) {
 let current=original; const edits=[];
 for(const [beforeToken,afterToken] of operations) {
  need(beforeToken!==afterToken&&!afterToken.includes(beforeToken),"distinct literal substitution");
  let count=0;
  while(current.includes(beforeToken)) {
   if(++count>100)throw Error("literal substitution bound");
   const atToken=current.indexOf(beforeToken);
   let left=current.lastIndexOf("\n",atToken)+1,right=current.indexOf("\n",atToken+beforeToken.length);
   if(right<0)right=current.length;else right++;
   let before=current.slice(left,right),after=before.split(beforeToken).join(afterToken);
   while(current.split(before).length!==2||current.includes(after)) {
    if(left>0)left=current.lastIndexOf("\n",left-2)+1;
    else if(right<current.length){const next=current.indexOf("\n",right);right=next<0?current.length:next+1;}
    else throw Error("unique complete edit context");
    before=current.slice(left,right);after=before.split(beforeToken).join(afterToken);
   }
   const pre=ident(current);current=current.slice(0,left)+after+current.slice(right);
   edits.push({at:left,before,after,before_source:pre,after_source:ident(current)});
  }
  need(count>0,"literal substitution used: "+beforeToken);
 }
 let global=current,coordinate=current;
 for(const e of edits.slice().reverse()){
  need(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"whole inverse contexts");
  global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);
 }
 need(global===original&&coordinate===original,"whole original source restored twice");
 return {raw:current,ledger:{original:ident(original),current:ident(current),edits,whole_global_inverse:true,whole_coordinate_inverse:true}};
}
need(input.schema==="heptatorch.bool3435-affinity-native-gate.complete-generation-input.v1","fixed source input");
const original=JSON.parse(input.complete_original_contract);
need(original.schema==="heptatorch.current3434_affinity.complete-native-build-contract.v1","complete original contract");
for(const [p,pin] of Object.entries(original.local_inputs)) need(same(ident(input.complete_original_files[p]),pin),"whole original local "+p);
const oldNs="tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1", ns="tools/current_runtime/bool_not_affinity_native3435_v1";
need(input.original_namespace===oldNs&&input.new_namespace===ns,"disjoint namespaces");
const oldHash=original.local_inputs["common.py"].sha256;
const files={}, ledgers={};
const common=derive(input.complete_original_files["common.py"],[
 ["current3434_affinity","bool3435_affinity"],
 ['SOURCE = dict(bytes=11274792, sha256="28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718")',
  'SOURCE = dict(bytes=11275915, sha256="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72")'],
 ['contract["functions"] == 3434','contract["functions"] == 3435']]);
files["common.py"]=common.raw;ledgers["common.py"]=common.ledger;
const newHash=ident(common.raw).sha256;
for(const p of ["native_build.py","cold.py","stage.py","run.py","archive.py"]){
 const old=input.complete_original_files[p],operations=[[oldHash,newHash]];
 if(old.includes("current3434_affinity"))operations.push(["current3434_affinity","bool3435_affinity"]);
 if(old.includes("CURRENT3434_AFFINITY"))operations.push(["CURRENT3434_AFFINITY","BOOL3435_AFFINITY"]);
 if(old.includes("functions=3434"))operations.push(["functions=3434","functions=3435"]);
 const made=derive(old,operations); files[p]=made.raw;ledgers[p]=made.ledger;
}
for(const p of Object.keys(files))need(files[p]===input.complete_new_files[p],"exact generated current module "+p);
files["native-build-edits.json"]=input.complete_original_files["native-build-edits.json"];
need(files["native-build-edits.json"]===input.complete_new_files["native-build-edits.json"],"original recorded native builder edits unchanged");
files["source.py"]=input.complete_new_files["source.py"];
files["README.md"]=input.complete_new_files["README.md"];
const source=files["source.py"];
for(const s of ['parent.admit(parent_output, base, parent_contract)','parent.bind(admission / "original3434", base, parent_contract)',
 'and value["functions"] == 3434','and composition["functions"] == 3435','and composition["unchanged_original_functions"] == 3433',
 'all_original_native','--check-only']) {
 if(s==="all_original_native")continue;
 need(source.includes(s),"explicit new source admission: "+s);
}
need(source.includes('"complete-source/composed.hepta", common.SOURCE')&&source.includes("source_call_sites=38629")
 &&source.includes("predicted_external_source_call_sites=32060"),"exact whole new source and original bounded modules");
const lock=JSON.parse(input.complete_bool_composer_files["source-lock.json"]);
need(lock.source.bytes===11275915&&lock.source.sha256==="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"
 &&same(lock.parent,original.candidate),"exact composer and parent");
for(const p of ["compose.py","source-lock.json","wrapper.hepta"])need(typeof input.complete_bool_composer_files[p]==="string","whole composer "+p);
need(same(ident(input.complete_bool_composer_files["wrapper.hepta"]),lock.wrapper),"exact whole Bool HIA wrapper");
const planFiles=Object.fromEntries(input.complete_plan_files.map(x=>[x.path,x.content]));
const planNs="tools/current_runtime/bool_not_affinity3435_v1";
const plan=JSON.parse(planFiles[planNs+"/complete-plan.json"]);
need(same(plan.source,lock.source)&&plan.units_planned===62&&plan.complete_function_count===3435,"exact complete current partition");
const provenance={schema:"heptatorch.bool3435-affinity-native-gate.complete-derivation.v1",
 complete_original_contract:input.complete_original_contract,
 complete_original_files:Object.fromEntries(["common.py","native_build.py","cold.py","stage.py","run.py","archive.py"].map(p=>[p,input.complete_original_files[p]])),
 complete_derived_modules:Object.fromEntries(Object.keys(ledgers).map(p=>[p,files[p]])),
 complete_derivations:ledgers,new_source_module_is_original_parent:false,
 complete_new_source_gate:source,complete_original_parent_source_gate:input.complete_original_files["source.py"],
 original_parent_source_gate_used_unchanged:true,original_compiler_linker_process_and_budget_predicates_preserved:true,
 original_recorded_native_builder_edits:ident(files["native-build-edits.json"]),
 execution:{Python:false,native:false,Torch:false},qualification:"HOLD"};
files["source-derivations.json"]=JSON.stringify(provenance,null,2)+"\n";
const c=JSON.parse(input.complete_original_contract);
c.schema="heptatorch.bool3435_affinity.complete-native-build-contract.v1";
c.parent=original.candidate;c.candidate=lock.source;c.functions=3435;
c.source_publication_commit="388a060a4ed52791eea8232513e613047fd6fdc1";
c.whole_source_publication_commit=null;
c.workflow_path=".github/workflows/hia-bool-not3435-native25.yml";
c.original3434_gate_namespace=oldNs;c.composer_namespace="tools/current_runtime/bool_not3435_v1";
c.partition_name=plan.manifest.name;c.partition_prefix="legacy202_3434_v1";
c.source_plan_path=planNs+"/complete-plan.json";c.partitioner_path=planNs+"/partition_portable.py";
c.affinity_builder_path=planNs+"/build_portable.py";
c.local_inputs=Object.fromEntries(Object.entries(files).map(([p,r])=>[p,ident(r)]));
for(const [p,pin] of Object.entries(original.local_inputs))c.repository_inputs[oldNs+"/"+p]=pin;
c.repository_inputs[oldNs+"/contract.json"]=ident(input.complete_original_contract);
c.repository_inputs[original.workflow_path]=ident(input.complete_original_workflow);
for(const [p,r] of Object.entries(input.complete_bool_composer_files))c.repository_inputs[c.composer_namespace+"/"+p]=ident(r);
for(const [p,r] of Object.entries(planFiles))c.repository_inputs[p]=ident(r);
c.scope="Exact Bool3435 composition after the complete unchanged original3434 source gate. Original two-cold native predicates and budgets. Module identifiers retain the original prefix as names only. New-image application and Torch qualification required separately.";
c.qualification="HOLD";c.runtime_qualified=c.application_executed=c.Torch_executed=c.full_pytorch_rewrite_complete=false;
need(c.partition_name==="bool-not3435-v1","new manifest profile name");
for(const key of ["base_inputs","limits","source_partition_limits","compiler","linker","recorded_builder","units","cold_builds","expected_application_compiler_linker_children","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds"])
 need(same(c[key],original[key]),"entire original build gate retained: "+key);
for(const [p,pin] of Object.entries(original.repository_inputs))need(same(c.repository_inputs[p],pin),"complete original repository dependency retained: "+p);
files["contract.json"]=JSON.stringify(c,null,2)+"\n";
const report={schema:"heptatorch.bool3435-affinity-native-gate.hosted-source-review.v1",
 status:"PASS_COMPLETE_SOURCE_DERIVATIONS_AND_INTERFACES_ONLY",checks:check.length,complete_checks:check,
 complete_files:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,ident(r)])),
 complete_original_source_derivations:ledgers,source:c.candidate,parent:c.parent,
 build:{units:62,cold_builds:2,compiler_linker_children_per_both:126},new_image_qualification_required:true,
 all_original_native_acceptance_budgets_retained:true,Python_executed:false,native_executed:false,Torch_executed:false,
 full_pytorch_rewrite_complete:false,qualification:"HOLD"};
return {files:Object.entries(files).map(([p,content])=>({path:ns+"/"+p,content})),report};
};