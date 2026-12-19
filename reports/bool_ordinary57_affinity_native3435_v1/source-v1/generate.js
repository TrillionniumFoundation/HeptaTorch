function buildBoolOrdinary57NativeGate(input,identity){
"use strict";
const checks=[],need=(v,m)=>{if(!v)throw Error("Bool+ordinary57 native gate: "+m);checks.push(m);};
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
need(eq(identity(input.complete_original_contract),{bytes:51502,sha256:"5d37398b54e929b3987859cf1ee9ca671ca01f575c8ad53c39399a09264a930b"}),"whole original Bool native gate contract");
const old=JSON.parse(input.complete_original_contract);
for(const[p,pin]of Object.entries(old.local_inputs))need(typeof input.complete_original_files[p]==="string"&&eq(identity(input.complete_original_files[p]),pin),"entire original gate source "+p);
need(/^[0-9a-f]{40}$/.test(input.source_publication_commit),"explicit fixed new source publication");
const source={bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"};
const ns="tools/current_runtime/bool_ordinary57_affinity_native3435_v1",sns="tools/current_runtime/bool_ordinary57_affinity3435_v1";
const sourceFiles=input.complete_composition_and_partition_files;
need(eq(Object.keys(sourceFiles).sort(),["compose.py","source-lock.json","wrapper.hepta","backward.hepta","complete-plan.json","partition_portable.py","build_portable.py"].sort()),"exact seven new source production files");
const lock=JSON.parse(sourceFiles["source-lock.json"]),plan=JSON.parse(sourceFiles["complete-plan.json"]);
need(eq(lock.source,source)&&eq(lock.bool_source,old.candidate)&&eq(lock.parent,old.parent)&&eq(plan.source,source),"entire source/Bool/original parent identities");
need(plan.units_planned===62&&plan.complete_function_count===3435&&plan.total_native_defined_functions===3463&&plan.global_exports===3446&&plan.dependency_constrained_regrouping.complete_call_sites===38629&&plan.dependency_constrained_regrouping.predicted_external_call_sites===32060,"unchanged complete compiler and source census");
need(eq(plan.unchanged_original_builder_limits,old.source_partition_limits)&&eq(identity(sourceFiles["build_portable.py"]),{bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"}),"all original source budget and whole builder");
function derive(original,operations){
 let current=original;const edits=[];
 for(const[beforeToken,afterToken]of operations){
  need(beforeToken&&beforeToken!==afterToken&&!afterToken.includes(beforeToken),"finite literal rewrite");
  let uses=0;
  while(current.includes(beforeToken)){need(++uses<=100,"bounded exact rewrite");
   const atToken=current.indexOf(beforeToken);let left=current.lastIndexOf("\n",atToken)+1,right=current.indexOf("\n",atToken+beforeToken.length);right=right<0?current.length:right+1;
   let before=current.slice(left,right),after=before.split(beforeToken).join(afterToken);
   while(current.split(before).length!==2||current.includes(after)){if(left>0)left=current.lastIndexOf("\n",left-2)+1;else if(right<current.length){const next=current.indexOf("\n",right);right=next<0?current.length:next+1;}else throw Error("unique whole rewrite context");before=current.slice(left,right);after=before.split(beforeToken).join(afterToken);}
   const prior=current;current=current.slice(0,left)+after+current.slice(right);edits.push({at:left,before,after,before_source:identity(prior),after_source:identity(current)});
  }
  need(uses>0,"rewrite present: "+beforeToken);
 }
 let global=current,coordinate=current;
 for(const e of edits.slice().reverse()){need(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"both complete inverse intervals");global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);}
 need(global===original&&coordinate===original,"both whole source inverses");
 return{raw:current,ledger:{original:identity(original),current:identity(current),edits,whole_global_inverse:true,whole_coordinate_inverse:true}};
}
const files={},ledgers={};
const common=derive(input.complete_original_files["common.py"],[
 ["bool3435_affinity","boolordinary57_3435_affinity"],
 ['SOURCE = dict(bytes=11275915, sha256="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72")','SOURCE = dict(bytes=11275912, sha256="598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a")']
]);files["common.py"]=common.raw;ledgers["common.py"]=common.ledger;
const oldHash=old.local_inputs["common.py"].sha256,newHash=identity(common.raw).sha256;
for(const name of["native_build.py","cold.py","stage.py","run.py","archive.py","source.py"]){
 const original=input.complete_original_files[name],operations=[[oldHash,newHash]];
 if(original.includes("bool3435_affinity"))operations.push(["bool3435_affinity","boolordinary57_3435_affinity"]);
 if(original.includes("BOOL3435_AFFINITY"))operations.push(["BOOL3435_AFFINITY","BOOL_ORDINARY57_3435_AFFINITY"]);
 if(name==="source.py"){
  operations.push(['"""Admit exact Bool3435 after the unchanged complete original3434 source gate."""','"""Admit exact Bool and ordinary57 composition after the complete original3434 gate."""']);
  operations.push(['"PASS_COMPLETE_BOOL_NOT3435_COMPOSITION"','"PASS_COMPLETE_BOOL_ORDINARY57_COMPOSITION"']);
  operations.push(['and composition["functions"] == 3435 and composition["unchanged_original_functions"] == 3433','and composition["functions"] == 3435 and composition["unchanged_original_functions"] == 3432']);
  operations.push(['and composition["changed_original_functions"] == ["rankn_i64_unary_tensor"]','and composition["changed_original_functions"] == ["rankn_i64_unary_tensor", "backward_command"]']);
  operations.push(["         and composition[\"complete_old_I64_declaration_inverse\"] is True\n         and all(composition[key] is False for key in (","         and composition[\"complete_old_I64_declaration_inverse\"] is True\n         and composition[\"bool_parent\"] == contract[\"bool_parent\"]\n         and composition[\"complete_Bool_parent_inverse\"] is True\n         and composition[\"complete_original_ABIs_preserved\"] is True\n         and composition[\"disjoint_feature_order_commutes\"] is True\n         and composition[\"ordinary57_original\"] == lock[\"ordinary57_original\"]\n         and composition[\"ordinary57_candidate\"] == lock[\"ordinary57_candidate\"]\n         and composition[\"retained3438_combined\"] is False\n         and composition[\"all22_qualified\"] is False\n         and all(composition[key] is False for key in ("]);
 }
 const out=derive(original,operations);files[name]=out.raw;ledgers[name]=out.ledger;
}
files["native-build-edits.json"]=input.complete_original_files["native-build-edits.json"];
files["README.md"]="# Bool3435 plus ordinary57 native gate\n\nThis separate namespace builds the exact 11,275,912-byte combined source. It retains the entire original3434 source admission, the published Bool wrapper and declaration-only fallback alias, and the approved single ordinary57 call-target change. The complete final source is pinned by SHA-256; historical source admissions do not qualify the new image.\n\nThe source composer restores the complete Bool3435 and original3434 sources in both inverse checks. The frozen plan preserves all 60 core group memberships and both independent support modules, and checks actual emitted order, declarations, ABIs, all function bodies, and the full 62-unit DAG. The source prediction is 38,629 calls and 32,060 external calls; it is not an actual ELF measurement.\n\nThe whole original compiler, input32/image16 linkers, per-unit checks, process argv/environment/EOF/timeout recording, 64-object hard limit, and all source/object/signature/block/instruction/parameter/link/image/stack budgets remain unchanged. Two fresh builds require 124 compilation and two linking children with complete physical byte comparisons. No old objects or image are reused.\n\nThe original 22-case application workflow owns runtime and Torch validation. This gate alone remains build-only. The original old17/current22 failures and the isolated ordinary57 case5 source result retain their own identities. The combined source has not been run in HIA VM, native, or Torch by this source derivation. Retained3438 helpers and Owner changes are not included.\n";
const provenance={schema:"heptatorch.bool-ordinary57.native-gate-source-derivation.v1",complete_original_contract:input.complete_original_contract,complete_original_files:Object.fromEntries(Object.keys(ledgers).map(n=>[n,input.complete_original_files[n]])),complete_derived_files:Object.fromEntries(Object.keys(ledgers).map(n=>[n,files[n]])),complete_derivations:ledgers,unchanged_native_builder_recording:identity(files["native-build-edits.json"]),all_original_toolchain_process_and_budget_predicates_preserved:true,qualification:"HOLD",Python_executed:false,native_executed:false,Torch_executed:false};
files["source-derivations.json"]=JSON.stringify(provenance,null,2)+"\n";
const c=JSON.parse(input.complete_original_contract);
c.schema="heptatorch.boolordinary57_3435_affinity.complete-native-build-contract.v1";c.candidate=source;c.bool_parent=old.candidate;c.source_publication_commit=input.source_publication_commit;c.whole_source_publication_commit=input.source_publication_commit;
c.workflow_path=".github/workflows/hia-bool-ordinary57-affinity3435-native22.yml";
c.source_component_publications={original3434:"71963650891872f738492a149e3b308c5bba743d",Bool3435:"38774524b3112b0195420f51c694fcafdde71f9d",ordinary57:"742fa060b5bf4fe75d682eb994d96ba4f0c768bb"};
c.partition_name=plan.manifest.name;c.source_plan_path=sns+"/complete-plan.json";c.partitioner_path=sns+"/partition_portable.py";c.affinity_builder_path=sns+"/build_portable.py";c.composer_namespace=sns;
c.local_inputs=Object.fromEntries(Object.entries(files).map(([n,s])=>[n,identity(s)]));
for(const[p,raw]of Object.entries(sourceFiles))c.repository_inputs[sns+"/"+p]=identity(raw);
c.scope="Exact published Bool3435 plus approved ordinary57 dispatch composition, after the unchanged complete original3434 source-only gate. Whole62 source emission and two native cold builds retain all original predicates and budgets. New application and Torch qualification required separately.";
c.qualification="HOLD";c.runtime_qualified=c.application_executed=c.Torch_executed=c.full_pytorch_rewrite_complete=false;
for(const key of["base_inputs","limits","source_partition_limits","compiler","linker","recorded_builder","units","cold_builds","functions","expected_application_compiler_linker_children","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","partition_prefix","parent","original3434_gate_namespace","source_checker_path","rng_path","owners_path"])
 need(eq(c[key],old[key]),"whole original gate contract retained: "+key);
for(const[p,pin]of Object.entries(old.repository_inputs))need(eq(c.repository_inputs[p],pin),"entire inherited repository input retained: "+p);
need(c.partition_name==="bool-ordinary57-3435-v1","exact new frozen manifest name");
files["contract.json"]=JSON.stringify(c,null,2)+"\n";
const report={schema:"heptatorch.bool-ordinary57.native-gate-source-review.v1",status:"PASS_COMPLETE_NATIVE_GATE_SOURCE_DERIVATION_ONLY",source,bool_parent:old.candidate,parent:old.parent,namespace:ns,source_namespace:sns,source_publication_commit:input.source_publication_commit,workflow_path:c.workflow_path,complete_file_identities:Object.fromEntries(Object.entries(files).map(([n,s])=>[n,identity(s)])),complete_derivations:ledgers,checks,check_count:checks.length,planned_build:{units:62,cold_builds:2,compiler_children:124,linker_children:2,total_children:126},all_original_native_predicates_and_budgets_retained:true,new_image_qualification_required:true,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
return{files:Object.fromEntries(Object.entries(files).map(([p,s])=>[ns+"/"+p,s])),contract:c,report};
}