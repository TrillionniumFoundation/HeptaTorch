"use strict";
function createViewAuditScratchSourceConsumers(U) {
 const cp=x=>JSON.parse(JSON.stringify(x)),enc=x=>JSON.stringify(x,null,2)+"\n";
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const canon=x=>enc(sort(x)),eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
 const pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const at=(path,raw)=>({path,...U.identity(raw)}),pair=raw=>{const p=U.identity(raw);return{bytes:p.bytes,sha256:p.sha256};};
 function run(B,M,helpers) {
  const checks=[],need=(v,m)=>{if(!v)throw Error("view_audit_scratch SOURCE consumers: "+m);checks.push(m);};
  for(const k of ["source","interface","old_plan","component","authored","composition","unit_inverse","normalized_edits","manifest","composer","composer_input","lineage","checker","lineage_controls","old_plan_manifest"])
   need(typeof B[k]?.raw==="string"&&eq(U.identity(B[k].raw),pin(B[k].pin)),"entire fixed "+k);
  const S0=JSON.parse(B.source.raw),S=cp(S0),K=JSON.parse(M.component.raw),R=JSON.parse(B.composition.raw);
  const prefix="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1",files=[],edits=[];
  const emit=(role,path,raw,before)=>{const f={role,path,raw,pin:at(path,raw),before:before??null};files.push(f);return f.pin;};
  emit("source_interface",prefix+"/source-candidate-interface.json",M.interface.raw,S0.source_interface);
  emit("manifest",prefix+"/manifest.json",M.manifest.raw,S0.manifest);
  emit("placement",prefix+"/placement-component.json",M.component.raw,S0.canonical_component);
  for(const name of M.metadata.revision.changed_current_units){
   const p=M.metadata.units.find(x=>x.name===name);
   emit("changed_unit",p.path,B["unit:"+name].raw,null);
  }
  const oldParts=JSON.parse(B.old_plan_manifest.raw).complete_ordered_parts,parts=[];
  for(let start=0,ordinal=0;start<M.plan.raw.length;start+=675000,ordinal++){
   const raw=M.plan.raw.slice(start,start+675000),path=prefix+"/complete-plan.json.parts/part-"+String(ordinal).padStart(3,"0")+".json.part";
   need(oldParts[ordinal].path===path,"exact old canonical plan part path");
   const p=emit("plan_part_"+ordinal,path,raw,oldParts[ordinal]);
   parts.push({ordinal,start,end_exclusive:start+raw.length,...p});
  }
  need(parts.length===7&&M.plan.raw.length===U.identity(M.plan.raw).bytes,"seven complete ASCII plan parts");
  const manifest={schema:"heptatorch.mse4005.scalar-view44-complete-physical-parts.v1",
   logical_path:S0.complete_plan_logical_path,whole:pin(M.plan.pin),encoding:"UTF-8",
   physical_part_max_bytes:675000,logical_aggregate_blob_created:false,logical_aggregate_GET_permitted:false,
   complete_original_bytes_verified:true,complete_ordered_parts:parts};
  const planManifestPin=emit("plan_manifest",prefix+"/complete-plan.json.parts-manifest.json",enc(manifest),S0.complete_plan_manifest);
  const binding=cp(S0.parent4005_scalar_binding);
  binding.component=cp(M.component.pin);binding.current_source=cp(R.source);binding.current_interface=cp(M.interface.pin);
  binding.current_plan=pin(M.plan.pin);binding.current_units=cp(M.metadata.units);
  const restore=cp(M.metadata.parentRestore);delete restore.parent_binding;
  const constants={
   VIEW_AUDIT_SCRATCH_PARENT_COMPONENT_NORMALIZED:pair(canon(JSON.parse(B.component.raw))),
   VIEW_AUDIT_SCRATCH_PARENT_BINDING:cp(S0.parent4005_scalar_binding),
   VIEW_AUDIT_SCRATCH_COMPONENT_REVISION:cp(M.metadata.componentRevision),
   VIEW_AUDIT_SCRATCH_AUTHORED:cp(M.metadata.revision.authored_component),
   VIEW_AUDIT_SCRATCH_NAMES:cp(M.metadata.names),VIEW_AUDIT_SCRATCH_REVISION:cp(M.metadata.revision),VIEW_AUDIT_SCRATCH_RESTORE:restore
  };
  let L=B.lineage.raw,C=B.checker.raw,LC=B.lineage_controls.raw;
  const target=role=>role==="lineage"?L:role==="controls"?LC:C;
  const put=(role,x)=>{if(role==="lineage")L=x;else if(role==="controls")LC=x;else C=x;};
  function literal(role,before,after,label){
   const value=target(role),offset=value.indexOf(before);
   need(before!==after&&offset>=0&&value.indexOf(before,offset+before.length)===-1,"one exact literal "+role+"/"+label);
   put(role,value.slice(0,offset)+after+value.slice(offset+before.length));
   edits.push({role,label,offset,before,after});
  }
  function getConstant(raw,name){
   const m=raw.match(new RegExp("^"+name+" = json.loads\\(r'''(.*)'''\\)\\n","m"));
   need(!!m,"complete original JSON constant "+name);return JSON.parse(m[1]);
  }
  function constant(role,name,value){
   const m=target(role).match(new RegExp("^"+name+" = .*\\n","m"));need(!!m,"one constant "+role+"/"+name);
   literal(role,m[0],name+" = json.loads(r'''"+JSON.stringify(value)+"''')\n",name);
  }
  function tokens(role,before,after,label){
   const re=new RegExp("\\b"+before+"\\b","g"),all=[...target(role).matchAll(re)].map(x=>x.index);
   need(all.length>0,"strict current count "+role+"/"+label);
   for(const offset of all.reverse()){const x=target(role);put(role,x.slice(0,offset)+after+x.slice(offset+String(before).length));edits.push({role,label,offset,before:String(before),after:String(after)});}
  }
  function fn(raw,name){const s=raw.indexOf("def "+name+"(");need(s>=0&&raw.indexOf("def "+name+"(",s+1)<0,"one complete function "+name);const e=raw.indexOf("\ndef ",s+1);return raw.slice(s,e<0?raw.length:e+1);}
  function changeFunction(name,transform,label){const before=fn(L,name),after=transform(before);literal("lineage",before,after,label);}
  const expected=getConstant(L,"EXPECTED_FUNCTIONS"),replacementNames=getConstant(L,"REPLACEMENTS");
  need(expected.length===13&&replacementNames.length===13&&M.metadata.expectedNew.length===1,"whole R7 parent and one appended audit body proof");
  constant("lineage","BINDING",binding);
  constant("lineage","EXPECTED_FUNCTIONS",expected.concat(M.metadata.expectedNew));
  constant("lineage","REPLACEMENTS",replacementNames.concat(M.metadata.names));
  constant("lineage","COMPONENT_NORMALIZED",pair(canon(K)));
  const inserted=Object.entries(constants).map(([k,v])=>k+" = json.loads(r'''"+JSON.stringify(v)+"''')\n").join("")+"\n"+helpers;
  literal("lineage","def restore_parameter_reply_placement(component):\n",inserted+"def restore_parameter_reply_placement(component):\n","fixed R7 pins and complete audit inverse helper layer");
  literal("lineage","def restore_parameter_reply_placement(component):\n    need(identity(encode(component)) == COMPONENT_NORMALIZED",
   "def restore_parameter_reply_placement(component):\n    component = restore_view_audit_scratch_placement(component)\n    need(identity(encode(component)) == VIEW_AUDIT_SCRATCH_PARENT_COMPONENT_NORMALIZED","restore entire R7 placement before exact unchanged Parameter ancestry");
  changeFunction("restore_parameter_reply_plan",s=>s.replace(/\bBINDING\b/g,"VIEW_AUDIT_SCRATCH_PARENT_BINDING"),"R7 plan validator retains its exact R7 binding");
  changeFunction("parameter_reply_parent_inverse",s=>{const loop='for row in component["replacements"][12:]:';need(s.split(loop).length===2,"one exact R7 Parameter appended-body loop");return s.replace(/\bBINDING\b/g,"VIEW_AUDIT_SCRATCH_PARENT_BINDING").replace(loop,'for row in restore_view_audit_scratch_placement(component)["replacements"][12:]:');},"R7 Parameter inverse retains exact R7 source, plan and replacement slice");
  literal("lineage",'"thirteen exact replacements and seven unchanged complete-body moves"','"fourteen exact replacements and seven unchanged complete-body moves"',"actual cumulative replacement count");
  literal("lineage",'and rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 27,\n         "whole thirteen-function candidate and twenty-seven literal forward/inverse edits")',
   'and rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 29,\n         "whole fourteen-function candidate and twenty-nine literal forward/inverse edits")',"all original and two new normalized edit proofs");
  literal("lineage",'"exact thirteen cumulative complete body replacements"','"exact fourteen cumulative complete body replacements"',"actual whole body population");
  literal("lineage",'need(sum(r["before"] == r["after"] for r in unit_rows) == 52,\n         "twelve changed and52 whole units unchanged from immutable scalar parent")',
   'need(sum(r["before"] == r["after"] for r in unit_rows) == 51,\n         "thirteen changed and51 whole units unchanged from immutable scalar parent")',"whole immutable scalar parent inverse count");
  literal("lineage",'    r5_current, r5_plan, r5_units, parameter_reply_proof = parameter_reply_parent_inverse(\n        component,current,plan,new_units,builder)',
   '    r7_current, r7_plan, r7_units, view_audit_scratch_proof = view_audit_scratch_parent_inverse(\n        component,current,plan,new_units,builder)\n    r5_current, r5_plan, r5_units, parameter_reply_proof = parameter_reply_parent_inverse(\n        component,r7_current,r7_plan,r7_units,builder)',"entire R7 unit aggregate and plan inverse before complete Parameter layer");
  literal("lineage",'exact_edits=27,unchanged_original_functions=3992,replaced_original_functions=13,',
   'exact_edits=29,unchanged_original_functions=3991,replaced_original_functions=14,',"actual cumulative inverse census");
  literal("lineage",'        complete_parameter_reply_parent_inverse=parameter_reply_proof,\n',
   '        complete_parameter_reply_parent_inverse=parameter_reply_proof,\n        complete_view_audit_scratch_parent_inverse=view_audit_scratch_proof,\n',"complete new proof keeps every old proof field");
  literal("lineage",'and value["exact_edits"] == 27 and value["unchanged_original_functions"] == 3992\n         and value["replaced_original_functions"] == 13',
   'and value["exact_edits"] == 29 and value["unchanged_original_functions"] == 3991\n         and value["replaced_original_functions"] == 14',"strict complete report population");
  literal("lineage",'    validate_parameter_reply_inverse(value["complete_parameter_reply_parent_inverse"],binding)',
   '    validate_view_audit_scratch_inverse(value["complete_view_audit_scratch_parent_inverse"],binding)\n    validate_parameter_reply_inverse(value["complete_parameter_reply_parent_inverse"],VIEW_AUDIT_SCRATCH_PARENT_BINDING)',"new proof validation then exact restored R7 proof validation");
  literal("lineage",'and sum(r["before"] == r["after"] for r in rows) == 52,\n         "complete64 inverse with exactly52 whole unchanged scalar-parent units")',
   'and sum(r["before"] == r["after"] for r in rows) == 51,\n         "complete64 inverse with exactly51 whole unchanged scalar-parent units")',"strict full report unit inverse census");
  literal("controls",'sum(r["exact_edits"] for r in details["complete_functions"]) == 27',
   'sum(r["exact_edits"] for r in details["complete_functions"]) == 29',"exact accumulated full edit census");
  literal("controls","actual thirteen complete component bodies and twenty-seven literal edits",
   "actual fourteen complete component bodies and twenty-nine literal edits","accurate unchanged17-control population label");
  const controlsPin=emit("lineage_controls",S0.lineage_controls.path,LC,S0.lineage_controls);
  const lineagePin=emit("lineage",prefix+"/lineage.py",L,S0.lineage);
  S.source={bytes:R.source.bytes,sha256:R.source.sha256};S.complete_source_identity=cp(R.source);
  S.complete_counts=cp(M.metadata.complete_counts);S.qualification_only_counts=cp(M.metadata.qualification);
  S.complete_units=cp(M.metadata.units);S.packing_strategy=cp(M.metadata.packing);
  S.canonical_component=cp(M.component.pin);S.source_interface=cp(M.interface.pin);
  S.complete_plan_identity=pin(M.plan.pin);S.complete_plan_manifest=planManifestPin;
  S.manifest=cp(M.manifest.pin);S.lineage=lineagePin;S.lineage_controls=controlsPin;S.parent4005_scalar_binding=binding;
  S.complete_inverse_layers.current_to4005_scalar={additions:0,exact_edits:29,replacements:14,unchanged_body_moves:7};
  S.view_audit_scratch_revision=cp(M.metadata.revision);
  S.view_audit_scratch_component=cp(M.metadata.revision.authored_component);
  S.view_audit_scratch_profile={
   function:"halfclone2806_global_dtype_audit",
   strict_node_validation_before_view_reference_tally:true,
   original_history_Saved_view_reference_counts_and_final_scratch_cleanup_preserved:true,
   original_Owner_commit_and_reply_encoder_preserved:true,
   component:cp(S.view_audit_scratch_component),source:cp(R.source),
   actual_internal_failure_branch_observed:false,actual_CPython:false,actual_native:false,actual_Torch:false};
  S.source_composition.canonical_component=cp(S.canonical_component);
  S.source_composition.constructor=cp(M.metadata.revision.constructor);S.source_composition.constructor_input=cp(M.metadata.revision.constructor_input);
  S.source_composition.source_candidate_interface=cp(S.source_interface);
  S.source_composition.view_audit_scratch_component=cp(S.view_audit_scratch_component);
  S.source_composition.view_audit_scratch_revision=cp(S.view_audit_scratch_revision);
  S.scope.all_R5_complete_function_bodies_except_leaf_requires_grad_preserved=false;
  S.scope.all_R7_complete_function_bodies_except_halfclone2806_global_dtype_audit_preserved=true;
  S.scope.view_audit_scratch_phase_order_SOURCE=true;S.scope.view_audit_scratch_phase_order_qualified=false;
  S.scope.F64_opcode116_permute_candidate_included=false;S.scope.nested_binary_DAG_candidate_included=false;
  S.view44_profile.placement_component=cp(S.canonical_component);
  S.required_actual_evidence.push("same-image view backward57 and full Owner audit success/refusal cleanup must be executed; this SOURCE-only successor transfers no R7 or earlier qualification");
  const D=cp(S.complete_aggregate_reconstruction_descriptor);
  D.source=cp(R.source);D.source_interface=cp(S.source_interface);D.plan_manifest=cp(S.complete_plan_manifest);
  D.plan=cp(S.complete_plan_identity);D.complete_units=cp(S.complete_units);
  S.complete_aggregate_reconstruction_descriptor=D;
  S.aggregate_reconstruction=emit("aggregate_reconstruction",prefix+"/aggregate-reconstruction.json",canon(D),S0.aggregate_reconstruction);
  const sourceRaw=canon(S),sourcePin=emit("source",prefix+"/contract.json",sourceRaw,at(prefix+"/contract.json",B.source.raw));
  for(const [name,value] of [["CONTRACT",pair(sourceRaw)],["SOURCE",S.source]]){
   const old=C.match(new RegExp("^"+name+" = .*\\n","m"));need(!!old,"whole exact checker "+name);
   literal("checker",old[0],name+" = "+JSON.stringify(value)+"\n","entire new "+name+" identity");
  }
  literal("checker","changed_units=12,whole_unchanged_units=52)","changed_units=13,whole_unchanged_units=51)","complete cumulative physical population");
  literal("checker",'and I["parameter_reply_revision"] == C["parameter_reply_revision"]\n',
   'and I["parameter_reply_revision"] == C["parameter_reply_revision"]\n         and I["view_audit_scratch_revision"] == C["view_audit_scratch_revision"]\n',"complete fixed new revision in source interface");
  literal("checker",'    component = decode(bind(C["canonical_component"]))\n    need(C["parameter_reply_component"]',
   '    component = decode(bind(C["canonical_component"]))\n    need(C["view_audit_scratch_component"] == L.VIEW_AUDIT_SCRATCH_AUTHORED\n         and C["view_audit_scratch_revision"] == L.VIEW_AUDIT_SCRATCH_REVISION,\n         "exact whole authored view-audit-scratch SOURCE dependency")\n    L.validate_view_audit_scratch_sources(component,bind(C["view_audit_scratch_component"]))\n    need(C["parameter_reply_component"]',"entire new authored dependency before original Parameter and all ancestors");
  literal("checker",'sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 52',
   'sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 51',"full report exact whole unchanged count");
  literal("checker",'sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 52,\n             "exact twelve changed and52 unchanged scalar-parent whole units"',
   'sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 51,\n             "exact thirteen changed and51 unchanged scalar-parent whole units"',"run exact complete unit inverse count");
  literal("checker","Thirteen replacements and seven historical intact moves reverse before unchanged4005 scalar.",
   "Fourteen replacements and seven historical intact moves reverse before unchanged4005 scalar.","actual full current source description");
  const checkerPin=emit("source_checker",prefix+"/check_source.py",C,at(prefix+"/check_source.py",B.checker.raw));
  need(eq(S.limits,S0.limits)&&eq(S.qualification,S0.qualification)&&S.native_execution_enabled===false&&S.native_image===null,"all original hard caps and no qualification transfer");
  need(eq(S.complete_counts.all_calls,S0.complete_counts.all_calls)&&eq(S.complete_counts.external_calls,S0.complete_counts.external_calls)
   &&eq(S.qualification_only_counts,S0.qualification_only_counts),"both entire graph call populations remain unchanged");
  for(const k of ["typed_calls","SSA","structure","original_builder","complete_original_state_functions","immediate_parent_contract","immediate_parent_checker","pure_math_group_revision","parameter_reply_revision","parameter_reply_component","parameter_reply_profile"])
   need(eq(S[k],S0[k]),"whole unchanged original dependency or Parameter proof "+k);
  for(const role of ["lineage","checker","controls"]){
   let current=target(role);
   for(const e of edits.filter(e=>e.role===role).slice().reverse()){
    need(current.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse literal "+e.role+"/"+e.label);
    current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);
   }
   need(current===B[role==="controls"?"lineage_controls":role].raw,"entire original R7 "+role+" exact bytes restored");
  }
  return {schema:"heptatorch.view_audit_scratch-canonical-source-consumers.v1",status:"SOURCE_CANDIDATE_ACTUAL_CPYTHON_NATIVE_PENDING",
   checks:checks.length,complete_checks:checks,files,complete_text_edits:edits,
   main:cp(M.metadata.complete_counts),probe:cp(M.metadata.qualification),cumulative_inverse:cp(R.cumulative_inverse),
   source:sourcePin,checker:checkerPin,lineage:lineagePin,interface:M.interface.pin,
   complete_plan_manifest:planManifestPin,complete_plan:pin(M.plan.pin),
   new_actual_source_dependency:cp(S.view_audit_scratch_component),existing_lineage_controls:17,existing_descriptor_controls:8,
   new_inverse_proof_field:"complete_view_audit_scratch_parent_inverse",
   actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,complete_graph_rerun:false};
 }
 return Object.freeze({run});
}