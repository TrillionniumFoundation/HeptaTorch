"use strict";
function createParameterReplySourceConsumers(U) {
 const cp=x=>JSON.parse(JSON.stringify(x)),enc=x=>JSON.stringify(x,null,2)+"\n";
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const canon=x=>enc(sort(x)),eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
 const pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const at=(path,raw)=>({path,...U.identity(raw)}),pair=raw=>{const p=U.identity(raw);return{bytes:p.bytes,sha256:p.sha256};};
 function run(B,M,helpers) {
  const checks=[],need=(v,m)=>{if(!v)throw Error("parameter_reply SOURCE consumers: "+m);checks.push(m);};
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
   PARAMETER_REPLY_PARENT_COMPONENT_NORMALIZED:pair(canon(JSON.parse(B.component.raw))),
   PARAMETER_REPLY_PARENT_BINDING:cp(S0.parent4005_scalar_binding),
   PARAMETER_REPLY_COMPONENT_REVISION:cp(M.metadata.componentRevision),
   PARAMETER_REPLY_AUTHORED:cp(M.metadata.revision.authored_component),
   PARAMETER_REPLY_NAMES:cp(M.metadata.names),PARAMETER_REPLY_REVISION:cp(M.metadata.revision),PARAMETER_REPLY_RESTORE:restore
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
  need(expected.length===12&&replacementNames.length===12&&M.metadata.expectedNew.length===1,"whole parent and one appended function proof");
  constant("lineage","BINDING",binding);
  constant("lineage","EXPECTED_FUNCTIONS",expected.concat(M.metadata.expectedNew));
  constant("lineage","REPLACEMENTS",replacementNames.concat(M.metadata.names));
  constant("lineage","COMPONENT_NORMALIZED",pair(canon(K)));
  const inserted=Object.entries(constants).map(([k,v])=>k+" = json.loads(r'''"+JSON.stringify(v)+"''')\n").join("")+"\n"+helpers;
  literal("lineage","def restore_pure_math_placement(component):\n",inserted+"def restore_pure_math_placement(component):\n","full R5 pins and strict parameter_reply inverse helpers");
  literal("lineage","def restore_pure_math_placement(component):\n    need(identity(encode(component)) == COMPONENT_NORMALIZED",
   "def restore_pure_math_placement(component):\n    component = restore_parameter_reply_placement(component)\n    need(identity(encode(component)) == PARAMETER_REPLY_PARENT_COMPONENT_NORMALIZED","restore complete R5 placement before all unchanged ancestor inverses");
  changeFunction("restore_pure_math_plan",s=>s.replace(/\bBINDING\b/g,"PARAMETER_REPLY_PARENT_BINDING"),"original R5 plan gate keeps exact R5 binding");
  changeFunction("pure_math_parent_inverse",s=>s.replace(/\bBINDING\b/g,"PARAMETER_REPLY_PARENT_BINDING"),"original six-move proof keeps exact R5 source and plan");
  literal("lineage",'"twelve exact replacements and seven unchanged complete-body moves"','"thirteen exact replacements and seven unchanged complete-body moves"',"actual cumulative replacement count");
  literal("lineage",'and rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 26,\n         "whole twelve-function candidate and twenty-six literal forward/inverse edits")',
   'and rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 27,\n         "whole thirteen-function candidate and twenty-seven literal forward/inverse edits")',"complete original and new normalized edit proofs");
  literal("lineage",'"exact twelve cumulative complete body replacements"','"exact thirteen cumulative complete body replacements"',"actual whole body population");
  literal("lineage",'need(sum(r["before"] == r["after"] for r in unit_rows) == 53,\n         "eleven changed and53 whole units unchanged from immutable scalar parent")',
   'need(sum(r["before"] == r["after"] for r in unit_rows) == 52,\n         "twelve changed and52 whole units unchanged from immutable scalar parent")',"whole immutable scalar parent inverse count");
  literal("lineage",'    pure_units, pure_plan, pure_proof = pure_math_parent_inverse(\n        component,current,plan,new_units,old_units,builder)',
   '    r5_current, r5_plan, r5_units, parameter_reply_proof = parameter_reply_parent_inverse(\n        component,current,plan,new_units,builder)\n    pure_units, pure_plan, pure_proof = pure_math_parent_inverse(\n        component,r5_current,r5_plan,r5_units,old_units,builder)',"exact R5 unit aggregate plan inverse before original six-move layer");
  literal("lineage",'exact_edits=26,unchanged_original_functions=3993,replaced_original_functions=12,',
   'exact_edits=27,unchanged_original_functions=3992,replaced_original_functions=13,',"actual cumulative inverse census");
  literal("lineage",'complete_joint_parent_inverse=joint_parent_unit_inverse(component,prior,current,pure_plan,pure_units),\n        complete_pure_math_parent_inverse=pure_proof,',
   'complete_joint_parent_inverse=joint_parent_unit_inverse(component,prior,r5_current,pure_plan,pure_units),\n        complete_pure_math_parent_inverse=pure_proof,\n        complete_parameter_reply_parent_inverse=parameter_reply_proof,',"all old layers receive exactly restored R5 body state");
  literal("lineage",'and value["exact_edits"] == 26 and value["unchanged_original_functions"] == 3993\n         and value["replaced_original_functions"] == 12',
   'and value["exact_edits"] == 27 and value["unchanged_original_functions"] == 3992\n         and value["replaced_original_functions"] == 13',"strict report cumulative population");
  literal("lineage",'    validate_pure_math_inverse(value["complete_pure_math_parent_inverse"],binding)',
   '    validate_parameter_reply_inverse(value["complete_parameter_reply_parent_inverse"],binding)\n    validate_pure_math_inverse(value["complete_pure_math_parent_inverse"],PARAMETER_REPLY_PARENT_BINDING)',"entire new inverse followed by exact old R5 proof validation");
  literal("lineage",'and sum(r["before"] == r["after"] for r in rows) == 53,\n         "complete64 inverse with exactly53 whole unchanged scalar-parent units")',
   'and sum(r["before"] == r["after"] for r in rows) == 52,\n         "complete64 inverse with exactly52 whole unchanged scalar-parent units")',"strict full report unit inverse count");
  literal("controls",'sum(r["exact_edits"] for r in details["complete_functions"]) == 26',
   'sum(r["exact_edits"] for r in details["complete_functions"]) == 27',"strict actual complete edit census");
  literal("controls","actual twelve complete component bodies and twenty-six literal edits",
   "actual thirteen complete component bodies and twenty-seven literal edits","accurate unchanged17-control population label");
  const controlsPin=emit("lineage_controls",S0.lineage_controls.path,LC,S0.lineage_controls);
  const lineagePin=emit("lineage",prefix+"/lineage.py",L,S0.lineage);
  S.source={bytes:R.source.bytes,sha256:R.source.sha256};S.complete_source_identity=cp(R.source);
  S.complete_counts=cp(M.metadata.complete_counts);S.qualification_only_counts=cp(M.metadata.qualification);
  S.complete_units=cp(M.metadata.units);S.packing_strategy=cp(M.metadata.packing);
  S.canonical_component=cp(M.component.pin);S.source_interface=cp(M.interface.pin);
  S.complete_plan_identity=pin(M.plan.pin);S.complete_plan_manifest=planManifestPin;
  S.manifest=cp(M.manifest.pin);S.lineage=lineagePin;S.lineage_controls=controlsPin;S.parent4005_scalar_binding=binding;
  S.complete_inverse_layers.current_to4005_scalar={additions:0,exact_edits:27,replacements:13,unchanged_body_moves:7};
  S.parameter_reply_revision=cp(M.metadata.revision);S.parameter_reply_component=cp(M.metadata.revision.authored_component);
  S.parameter_reply_profile={opcode:90,function:"leaf_requires_grad",request_local_reference_resolution:"resolve_handle after original public_node validation",
   original_dtype_leaf_flag_checks_preserved:true,original_Owner_commit_and_reply_encoder_preserved:true,
   component:cp(S.parameter_reply_component),source:cp(R.source),actual_CPython:false,actual_native:false,actual_Torch:false};
  S.source_composition.canonical_component=cp(S.canonical_component);
  S.source_composition.constructor=cp(M.metadata.revision.constructor);S.source_composition.constructor_input=cp(M.metadata.revision.constructor_input);
  S.source_composition.source_candidate_interface=cp(S.source_interface);
  S.source_composition.parameter_reply_component=cp(S.parameter_reply_component);S.source_composition.parameter_reply_revision=cp(S.parameter_reply_revision);
  S.scope.all_R4_function_bodies_and_actual_call_targets_preserved=false;
  S.scope.all_R5_complete_function_bodies_except_leaf_requires_grad_preserved=true;
  S.scope.Parameter_request_local_reference_reply_SOURCE=true;S.scope.Parameter_request_local_reference_reply_qualified=false;
  S.scope.F64_opcode116_permute_candidate_included=false;S.scope.nested_binary_DAG_candidate_included=false;
  S.view44_profile.placement_component=cp(S.canonical_component);
  S.required_actual_evidence=S.required_actual_evidence.map(x=>x==="main31700 and probe31707 actual ELF rows; original strict32768 boundary"?"main31701 and probe31708 actual ELF rows; original strict32768 boundary":x);
  S.required_actual_evidence.push("same-image original atomic Parameter opcode19+90 public postconditions must be executed; this SOURCE-only successor transfers no R4 or R5 qualification");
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
  tokens("checker",45255,45256,"actual main total calls");tokens("checker",31700,31701,"actual main external calls");
  tokens("checker",45263,45264,"actual probe total calls");tokens("checker",31707,31708,"actual probe external calls");
  literal("checker","changed_units=11,whole_unchanged_units=53)","changed_units=12,whole_unchanged_units=52)","complete cumulative physical population");
  literal("checker",'and I["pure_math_group_revision"] == C["pure_math_group_revision"]\n',
   'and I["pure_math_group_revision"] == C["pure_math_group_revision"]\n         and I["parameter_reply_revision"] == C["parameter_reply_revision"]\n',"complete fixed parameter_reply revision in interface");
  literal("checker",'    component = decode(bind(C["canonical_component"]))\n    need(C["pure_math_component"]',
   '    component = decode(bind(C["canonical_component"]))\n    need(C["parameter_reply_component"] == L.PARAMETER_REPLY_AUTHORED\n         and C["parameter_reply_revision"] == L.PARAMETER_REPLY_REVISION,\n         "exact whole authored parameter_reply SOURCE dependency")\n    L.validate_parameter_reply_sources(component,bind(C["parameter_reply_component"]))\n    need(C["pure_math_component"]',"complete new authored dependency bound before source and old ancestry");
  literal("checker",'sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 53',
   'sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 52',"full report exact whole unchanged count");
  literal("checker",'sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 53,\n             "exact eleven changed and53 unchanged scalar-parent whole units"',
   'sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 52,\n             "exact twelve changed and52 unchanged scalar-parent whole units"',"run exact complete unit inverse count");
  literal("checker","Eight replacements and one historical intact move reverse before unchanged4005 scalar.",
   "Thirteen replacements and seven historical intact moves reverse before unchanged4005 scalar.","accurate current source description");
  const checkerPin=emit("source_checker",prefix+"/check_source.py",C,at(prefix+"/check_source.py",B.checker.raw));
  need(eq(S.limits,S0.limits)&&eq(S.qualification,S0.qualification)&&S.native_execution_enabled===false&&S.native_image===null,"every hard cap and no qualification transfer");
  for(const k of ["typed_calls","SSA","structure","original_builder","complete_original_state_functions","immediate_parent_contract","immediate_parent_checker","pure_math_group_revision"])
   need(eq(S[k],S0[k]),"whole unchanged original dependency "+k);
  for(const role of ["lineage","checker","controls"]){
   let current=target(role);
   for(const e of edits.filter(e=>e.role===role).slice().reverse()){
    need(current.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse literal "+e.role+"/"+e.label);
    current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);
   }
   need(current===B[role==="controls"?"lineage_controls":role].raw,"entire original R5 "+role+" exact bytes restored");
  }
  return {schema:"heptatorch.parameter_reply-canonical-source-consumers.v1",status:"SOURCE_CANDIDATE_ACTUAL_CPYTHON_NATIVE_PENDING",
   checks:checks.length,complete_checks:checks,files,complete_text_edits:edits,
   main:cp(M.metadata.complete_counts),probe:cp(M.metadata.qualification),cumulative_inverse:cp(R.cumulative_inverse),
   source:sourcePin,checker:checkerPin,lineage:lineagePin,interface:M.interface.pin,
   complete_plan_manifest:planManifestPin,complete_plan:pin(M.plan.pin),
   new_actual_source_dependency:cp(S.parameter_reply_component),existing_lineage_controls:17,existing_descriptor_controls:8,
   actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,complete_graph_rerun:false};
 }
 return Object.freeze({run});
}