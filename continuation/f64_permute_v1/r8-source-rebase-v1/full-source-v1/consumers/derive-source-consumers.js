"use strict";
function createPermuteSourceConsumers(U) {
 const cp=x=>JSON.parse(JSON.stringify(x)),enc=x=>JSON.stringify(x,null,2)+"\n";
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const canon=x=>enc(sort(x)),eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
 const pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const at=(path,raw)=>({path,...U.identity(raw)}),pair=raw=>{const p=U.identity(raw);return{bytes:p.bytes,sha256:p.sha256};};
 function run(B,M,helpers) {
  const checks=[],need=(v,m)=>{if(!v)throw Error("permute SOURCE consumers: "+m);checks.push(m);};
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
   emit("changed_unit",p.path,B["unit:"+name].raw,S0.complete_units.find(q=>q.path===p.path)??null);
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
   PERMUTE_PARENT_COMPONENT_NORMALIZED:pair(canon(JSON.parse(B.component.raw))),
   PERMUTE_PARENT_BINDING:cp(S0.parent4005_scalar_binding),
   PERMUTE_COMPONENT_REVISION:cp(M.metadata.componentRevision),
   PERMUTE_AUTHORED:cp(M.metadata.revision.authored_component),
   PERMUTE_NAMES:cp(M.metadata.names),PERMUTE_REVISION:cp(M.metadata.revision),PERMUTE_RESTORE:restore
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
  need(expected.length===14&&replacementNames.length===14&&M.metadata.expectedNew.length===6,"whole R8 parent and six appended function proofs");
  constant("lineage","BINDING",binding);
  constant("lineage","EXPECTED_FUNCTIONS",expected.concat(M.metadata.expectedNew));
  constant("lineage","REPLACEMENTS",replacementNames.concat(M.metadata.names));
  constant("lineage","COMPONENT_NORMALIZED",pair(canon(K)));
  const inserted=Object.entries(constants).map(([k,v])=>k+" = json.loads(r'''"+JSON.stringify(v)+"''')\n").join("")+"\n"+helpers;
  literal("lineage","def restore_view_audit_scratch_placement(component):\n",inserted+"def restore_view_audit_scratch_placement(component):\n","complete R8 pins and strict permute inverse helpers");
  literal("lineage","def restore_view_audit_scratch_placement(component):\n    need(identity(encode(component)) == COMPONENT_NORMALIZED",
   "def restore_view_audit_scratch_placement(component):\n    component = restore_permute_placement(component)\n    need(identity(encode(component)) == PERMUTE_PARENT_COMPONENT_NORMALIZED","restore complete R8 placement before all unchanged ancestor inverses");
  changeFunction("restore_view_audit_scratch_plan",s=>s.replace(/\bBINDING\b/g,"PERMUTE_PARENT_BINDING"),"original R8 plan gate keeps exact R8 binding");
  changeFunction("view_audit_scratch_parent_inverse",s=>{
   const old='for row in component["replacements"][13:]:',next='for row in restore_permute_placement(component)["replacements"][13:]:';
   need(s.split(old).length===2,"exact one R8 audit inverse slice");
   return s.replace(/\bBINDING\b/g,"PERMUTE_PARENT_BINDING").replace(old,next);
  },"original audit inverse receives complete restored R8 component and binding");
  literal("lineage",'"fourteen exact replacements and seven unchanged complete-body moves"','"twenty exact replacements and seven unchanged complete-body moves"',"actual cumulative replacement count");
  literal("lineage",'and rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 29,\n         "whole fourteen-function candidate and twenty-nine literal forward/inverse edits")',
   'and rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 42,\n         "whole twenty-function candidate and forty-two literal forward/inverse edits")',"complete original and new normalized edit proofs");
  literal("lineage",'"exact fourteen cumulative complete body replacements"','"exact twenty cumulative complete body replacements"',"actual whole body population");
  literal("lineage",'need(sum(r["before"] == r["after"] for r in unit_rows) == 51,\n         "thirteen changed and51 whole units unchanged from immutable scalar parent")',
   'need(sum(r["before"] == r["after"] for r in unit_rows) == 49,\n         "fifteen changed and49 whole units unchanged from immutable scalar parent")',"whole immutable scalar parent inverse count");
  literal("lineage",'    r7_current, r7_plan, r7_units, view_audit_scratch_proof = view_audit_scratch_parent_inverse(\n        component,current,plan,new_units,builder)',
   '    r8_current, r8_plan, r8_units, permute_proof = permute_parent_inverse(\n        component,current,plan,new_units,builder)\n    r7_current, r7_plan, r7_units, view_audit_scratch_proof = view_audit_scratch_parent_inverse(\n        component,r8_current,r8_plan,r8_units,builder)',"exact R8 aggregate plan and units restored before unchanged R8 to R7 to R5 layers");
  literal("lineage",'exact_edits=29,unchanged_original_functions=3991,replaced_original_functions=14,',
   'exact_edits=42,unchanged_original_functions=3985,replaced_original_functions=20,',"actual cumulative inverse census");
  literal("lineage",'        complete_view_audit_scratch_parent_inverse=view_audit_scratch_proof,',
   '        complete_view_audit_scratch_parent_inverse=view_audit_scratch_proof,\n        complete_permute_parent_inverse=permute_proof,',"retain all original layers and append complete R8 parent inverse");
  literal("lineage",'and value["exact_edits"] == 29 and value["unchanged_original_functions"] == 3991\n         and value["replaced_original_functions"] == 14',
   'and value["exact_edits"] == 42 and value["unchanged_original_functions"] == 3985\n         and value["replaced_original_functions"] == 20',"strict report cumulative population");
  literal("lineage",'    validate_view_audit_scratch_inverse(value["complete_view_audit_scratch_parent_inverse"],binding)',
   '    validate_permute_inverse(value["complete_permute_parent_inverse"],binding)\n    validate_view_audit_scratch_inverse(value["complete_view_audit_scratch_parent_inverse"],PERMUTE_PARENT_BINDING)',"entire new inverse followed by exact R8 audit and all unchanged ancestor validation");
  literal("lineage",'and sum(r["before"] == r["after"] for r in rows) == 51,\n         "complete64 inverse with exactly51 whole unchanged scalar-parent units")',
   'and sum(r["before"] == r["after"] for r in rows) == 49,\n         "complete64 inverse with exactly49 whole unchanged scalar-parent units")',"strict full report unit inverse count");
  literal("controls",'sum(r["exact_edits"] for r in details["complete_functions"]) == 29',
   'sum(r["exact_edits"] for r in details["complete_functions"]) == 42',"strict actual complete edit census");
  literal("controls","actual fourteen complete component bodies and twenty-nine literal edits",
   "actual twenty complete component bodies and forty-two literal edits","accurate unchanged17-control population label");
  const controlsPin=emit("lineage_controls",S0.lineage_controls.path,LC,S0.lineage_controls);
  const lineagePin=emit("lineage",prefix+"/lineage.py",L,S0.lineage);
  S.source={bytes:R.source.bytes,sha256:R.source.sha256};S.complete_source_identity=cp(R.source);
  S.complete_counts=cp(M.metadata.complete_counts);S.qualification_only_counts=cp(M.metadata.qualification);
  S.complete_units=cp(M.metadata.units);S.packing_strategy=cp(M.metadata.packing);
  S.canonical_component=cp(M.component.pin);S.source_interface=cp(M.interface.pin);
  S.complete_plan_identity=pin(M.plan.pin);S.complete_plan_manifest=planManifestPin;
  S.manifest=cp(M.manifest.pin);S.lineage=lineagePin;S.lineage_controls=controlsPin;S.parent4005_scalar_binding=binding;
  S.complete_inverse_layers.current_to4005_scalar={additions:0,exact_edits:42,replacements:20,unchanged_body_moves:7};
  S.permute_revision=cp(M.metadata.revision);S.permute_component=cp(M.metadata.revision.authored_component);
  S.permute_profile={opcode:116,dtype:4,ranks:[0,1,2,3,4],kind:44,tracked_max_numel:256,
   direct_AD_parent_offset:48,flattened_storage_root_offset:640,original_F32_permute_path_preserved:true,
   component:cp(S.permute_component),source:cp(R.source),actual_CPython:false,actual_native:false,actual_Torch:false};
  S.source_composition.canonical_component=cp(S.canonical_component);
  S.source_composition.constructor=cp(M.metadata.revision.constructor);S.source_composition.constructor_input=cp(M.metadata.revision.constructor_input);
  S.source_composition.source_candidate_interface=cp(S.source_interface);
  S.source_composition.permute_component=cp(S.permute_component);S.source_composition.permute_revision=cp(S.permute_revision);
  S.scope.all_R4_function_bodies_and_actual_call_targets_preserved=false;
  S.scope.all_R7_complete_function_bodies_except_halfclone2806_global_dtype_audit_preserved=false;
  S.scope.all_R8_complete_function_bodies_except_six_permute_replacements_preserved=true;
  S.scope.F64_opcode116_permute_candidate_included=true;
  S.scope.F64_opcode116_permute_SOURCE=true;S.scope.F64_opcode116_permute_qualified=false;
  S.scope.F64_permute_nested_valid_nonoverlapping_kind44_SOURCE=true;
  S.scope.nested_binary_DAG_candidate_included=false;
  S.view44_profile.placement_component=cp(S.canonical_component);
  S.required_actual_evidence=S.required_actual_evidence.map(x=>x==="main31701 and probe31708 actual ELF rows; original strict32768 boundary"?"main31738 and probe31745 actual ELF rows; original strict32768 boundary":x);
  S.required_actual_evidence.push("same-image opcode116 F64 permutation and kind44 chain cases must be executed; this SOURCE-only successor transfers no R8 or earlier qualification");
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
  tokens("checker",45256,45297,"actual main total calls");tokens("checker",31701,31738,"actual main external calls");
  tokens("checker",45264,45305,"actual probe total calls");tokens("checker",31708,31745,"actual probe external calls");
  literal("checker","changed_units=13,whole_unchanged_units=51)","changed_units=15,whole_unchanged_units=49)","complete cumulative physical population");
  literal("checker",'and I["view_audit_scratch_revision"] == C["view_audit_scratch_revision"]\n',
   'and I["view_audit_scratch_revision"] == C["view_audit_scratch_revision"]\n         and I["permute_revision"] == C["permute_revision"]\n',"complete fixed permute revision in interface");
  literal("checker",'    component = decode(bind(C["canonical_component"]))\n    need(C["view_audit_scratch_component"]',
   '    component = decode(bind(C["canonical_component"]))\n    need(C["permute_component"] == L.PERMUTE_AUTHORED\n         and C["permute_revision"] == L.PERMUTE_REVISION,\n         "exact whole authored R8-based permute SOURCE dependency")\n    L.validate_permute_sources(component,bind(C["permute_component"]))\n    need(C["view_audit_scratch_component"]',"complete new authored dependency bound before source and old ancestry");
  literal("checker",'sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 51',
   'sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 49',"full report exact whole unchanged count");
  literal("checker",'sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 51,\n             "exact thirteen changed and51 unchanged scalar-parent whole units"',
   'sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 49,\n             "exact fifteen changed and49 unchanged scalar-parent whole units"',"run exact complete unit inverse count");
  literal("checker","Fourteen replacements and seven historical intact moves reverse before unchanged4005 scalar.",
   "Twenty replacements and seven historical intact moves reverse before unchanged4005 scalar.","accurate current source description");
  const checkerPin=emit("source_checker",prefix+"/check_source.py",C,at(prefix+"/check_source.py",B.checker.raw));
  need(eq(S.limits,S0.limits)&&eq(S.qualification,S0.qualification)&&S.native_execution_enabled===false&&S.native_image===null,"every hard cap and no qualification transfer");
  for(const k of ["typed_calls","SSA","structure","original_builder","complete_original_state_functions","immediate_parent_contract","immediate_parent_checker","pure_math_group_revision","parameter_reply_revision","view_audit_scratch_revision"])
   need(eq(S[k],S0[k]),"whole unchanged original dependency "+k);
  for(const role of ["lineage","checker","controls"]){
   let current=target(role);
   for(const e of edits.filter(e=>e.role===role).slice().reverse()){
    need(current.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse literal "+e.role+"/"+e.label);
    current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);
   }
   need(current===B[role==="controls"?"lineage_controls":role].raw,"entire original R8 "+role+" exact bytes restored");
  }
  return {schema:"heptatorch.permute-canonical-source-consumers.v1",status:"SOURCE_CANDIDATE_ACTUAL_CPYTHON_NATIVE_PENDING",
   checks:checks.length,complete_checks:checks,files,complete_text_edits:edits,
   main:cp(M.metadata.complete_counts),probe:cp(M.metadata.qualification),cumulative_inverse:cp(R.cumulative_inverse),
   source:sourcePin,checker:checkerPin,lineage:lineagePin,interface:M.interface.pin,
   complete_plan_manifest:planManifestPin,complete_plan:pin(M.plan.pin),
   new_actual_source_dependency:cp(S.permute_component),existing_lineage_controls:17,existing_descriptor_controls:8,
   actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,complete_graph_rerun:false};
 }
 return Object.freeze({run});
}