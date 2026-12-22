"use strict";
function createPureMathSourceConsumers(U) {
 const cp=x=>JSON.parse(JSON.stringify(x)),enc=x=>JSON.stringify(x,null,2)+"\n";
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const canon=x=>enc(sort(x)),eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
 const pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const at=(path,raw)=>({path,...U.identity(raw)});
 const pair=raw=>{const p=U.identity(raw);return{bytes:p.bytes,sha256:p.sha256};};
 function run(B,M,helpers) {
  const checks=[],need=(v,m)=>{if(!v)throw Error("pure-math SOURCE consumers: "+m);checks.push(m);};
  for(const role of ["source","interface","old_plan","formal_plan","component","authored","ready","unit_inverse","manifest","composer","composer_input","lineage","checker","lineage_controls","old_plan_manifest"])
   need(typeof B[role]?.raw==="string"&&eq(U.identity(B[role].raw),pin(B[role].pin)),"entire fixed "+role);
  const S0=JSON.parse(B.source.raw),K=JSON.parse(B.component.raw),S=cp(S0);
  const prefix="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1",files=[],edits=[];
  const emit=(role,path,raw,before)=>{const f={role,path,raw,pin:at(path,raw),before:before??null};files.push(f);return f.pin;};
  emit("source_interface",prefix+"/source-candidate-interface.json",M.interface.raw,S0.source_interface);
  emit("manifest",prefix+"/manifest.json",M.manifest.raw,S0.manifest);
  emit("placement",prefix+"/placement-component.json",B.component.raw,S0.canonical_component);
  for(const name of M.metadata.revision.changed_current_units){
   const p=M.metadata.units.find(x=>x.name===name);
   emit("changed_unit",p.path,B["unit:"+name].raw,null);
  }
  const oldParts=JSON.parse(B.old_plan_manifest.raw).complete_ordered_parts;
  const parts=[];for(let start=0,ordinal=0;start<M.plan.raw.length;start+=675000,ordinal++){
   const raw=M.plan.raw.slice(start,start+675000),path=prefix+"/complete-plan.json.parts/part-"+String(ordinal).padStart(3,"0")+".json.part";
   need(oldParts[ordinal].path===path,"complete old canonical part path");
   const p=emit("plan_part_"+ordinal,path,raw,oldParts[ordinal]);
   parts.push({ordinal,start,end_exclusive:start+raw.length,...p});
  }
  need(parts.length===7&&M.plan.raw.length===U.identity(M.plan.raw).bytes,"seven complete ASCII plan chunks");
  const manifest={schema:"heptatorch.mse4005.scalar-view44-complete-physical-parts.v1",
   logical_path:S0.complete_plan_logical_path,whole:pin(M.plan.pin),encoding:"UTF-8",
   physical_part_max_bytes:675000,logical_aggregate_blob_created:false,logical_aggregate_GET_permitted:false,
   complete_original_bytes_verified:true,complete_ordered_parts:parts};
  const planManifestPin=emit("plan_manifest",prefix+"/complete-plan.json.parts-manifest.json",enc(manifest),S0.complete_plan_manifest);
  const binding=cp(S0.parent4005_scalar_binding);
  binding.component={path:prefix+"/placement-component.json",...pin(B.component.pin)};
  binding.current_interface=cp(M.interface.pin);binding.current_plan=pin(M.plan.pin);binding.current_units=cp(M.metadata.units);
  const restore=cp(M.metadata.parentRestore);delete restore.complete_unit_inverses;
  const constants={
   PURE_MATH_PARENT_COMPONENT_NORMALIZED:pair(canon(JSON.parse(M.prior_component.raw))),
   PURE_MATH_COMPONENT_REVISION:K.pure_math_group_revision,
   PURE_MATH_AUTHORED:M.metadata.revision.authored_component,
   PURE_MATH_REVISION:M.metadata.revision,PURE_MATH_RESTORE:restore
  };
  let L=B.lineage.raw,C=B.checker.raw;
  const target=(role)=>role==="lineage"?L:C;
  function put(role,value){if(role==="lineage")L=value;else C=value;}
  function literal(role,before,after,label){
   const value=target(role),offset=value.indexOf(before);
   need(before!==after&&offset>=0&&value.indexOf(before,offset+before.length)===-1,"one literal "+role+"/"+label);
   put(role,value.slice(0,offset)+after+value.slice(offset+before.length));
   edits.push({role,label,offset,before,after});
  }
  function constant(role,name,value){
   const m=target(role).match(new RegExp("^"+name+" = .*\\n","m"));
   need(!!m,"one constant "+role+"/"+name);
   literal(role,m[0],name+" = json.loads(r'''"+JSON.stringify(value)+"''')\n",name);
  }
  function tokens(role,before,after,label){
   const value=target(role),re=new RegExp("\\b"+before+"\\b","g"),all=[...value.matchAll(re)].map(x=>x.index);
   need(all.length>0,"existing strict count "+role+"/"+label);
   for(const offset of all.reverse()){const x=target(role);put(role,x.slice(0,offset)+after+x.slice(offset+String(before).length));edits.push({role,label,offset,before:String(before),after:String(after)});}
  }
  constant("lineage","BINDING",binding);
  constant("lineage","EXPECTED_MOVES",M.metadata.moves);
  constant("lineage","COMPONENT_NORMALIZED",pair(canon(K)));
  const inserted=Object.entries(constants).map(([k,v])=>k+" = json.loads(r'''"+JSON.stringify(v)+"''')\n").join("")+"\n"+helpers;
  literal("lineage","def restore_joint_placement(component):\n",""+inserted+"def restore_joint_placement(component):\n","fixed relocation dependencies and exact inverse helpers");
  literal("lineage",'def restore_joint_placement(component):\n    need(identity(encode(component)) == COMPONENT_NORMALIZED',
   'def restore_joint_placement(component):\n    component = restore_pure_math_placement(component)\n    need(identity(encode(component)) == PURE_MATH_PARENT_COMPONENT_NORMALIZED',"strip only exact six moves before unchanged joint inverse");
  literal("lineage",'"twelve exact replacements and the original unchanged complete-body move"',
   '"twelve exact replacements and seven unchanged complete-body moves"',"accurate complete move description");
  literal("lineage",'"one complete intact exported function moved without body or ABI change"',
   '"each complete intact exported function moved without body or ABI change"',"each of seven complete moves");
  literal("lineage",'need(sum(r["before"] == r["after"] for r in unit_rows) == 57,\n         "seven changed and57 whole units unchanged from immutable scalar parent")',
   'need(sum(r["before"] == r["after"] for r in unit_rows) == 53,\n         "eleven changed and53 whole units unchanged from immutable scalar parent")',"derived full scalar-parent unit inverse population");
  literal("lineage",'    target_population(old_units); target_population(new_units)\n    return dict(',
   '    target_population(old_units); target_population(new_units)\n    pure_units, pure_plan, pure_proof = pure_math_parent_inverse(\n        component,current,plan,new_units,old_units,builder)\n    return dict(',"actual six-move whole-unit and plan inverse before old joint proof");
  literal("lineage",'complete_joint_parent_inverse=joint_parent_unit_inverse(component,prior,current,plan,new_units),\n        new_functions=0,old_function_moves=1,complete_moves=EXPECTED_MOVES,',
   'complete_joint_parent_inverse=joint_parent_unit_inverse(component,prior,current,pure_plan,pure_units),\n        complete_pure_math_parent_inverse=pure_proof,\n        new_functions=0,old_function_moves=7,complete_moves=EXPECTED_MOVES,',"complete prior joint proof plus strict current relocation proof");
  literal("lineage",'and value["old_function_moves"] == 1 and value["complete_moves"] == EXPECTED_MOVES',
   'and value["old_function_moves"] == 7 and value["complete_moves"] == EXPECTED_MOVES',"seven complete moves in proof");
  literal("lineage",'zip(current_rows,JOINT_REVISION["current_published_units"],binding["current_units"])',
   'zip(current_rows,JOINT_REVISION["current_published_units"],PURE_MATH_RESTORE["parent_units"])',"old joint proof ends at exact R4 units");
  literal("lineage",'    rows = value["complete_unit_inverses"]\n    need(len(rows) == 64 and sum(r["before"] == r["after"] for r in rows) == 57,\n         "complete64 inverse with exactly57 whole unchanged scalar-parent units")\n    for row,old,new in zip(rows,binding["parent_units"],binding["current_units"]):',
   '    validate_pure_math_inverse(value["complete_pure_math_parent_inverse"],binding)\n    rows = value["complete_unit_inverses"]\n    current = {p["name"]:p for p in binding["current_units"]}\n    need(len(rows) == len(current) == len(binding["current_units"]) == 64\n         and [r["name"] for r in rows] == [p["name"] for p in binding["parent_units"]]\n         and sum(r["before"] == r["after"] for r in rows) == 53,\n         "complete64 inverse with exactly53 whole unchanged scalar-parent units")\n    for row,old in zip(rows,binding["parent_units"]):\n        new = current[old["name"]]',"exact name-bound before/after rows across verified module order");
  const lineagePin=emit("lineage",prefix+"/lineage.py",L,S0.lineage);
  S.complete_counts=cp(M.metadata.complete_counts);S.qualification_only_counts=cp(M.metadata.qualification);
  S.complete_units=cp(M.metadata.units);S.packing_strategy=cp(M.metadata.packing);
  S.canonical_component=cp(binding.component);S.source_interface=cp(M.interface.pin);
  S.complete_plan_identity=pin(M.plan.pin);S.complete_plan_manifest=planManifestPin;
  S.manifest=cp(M.manifest.pin);S.lineage=lineagePin;S.parent4005_scalar_binding=binding;
  S.complete_inverse_layers.current_to4005_scalar.unchanged_body_moves=7;
  S.pure_math_group_revision=cp(M.metadata.revision);S.pure_math_component=cp(M.metadata.revision.authored_component);
  S.source_composition.canonical_component=cp(S.canonical_component);
  S.source_composition.constructor=cp(M.metadata.revision.formal_composer);
  S.source_composition.constructor_input=cp(M.metadata.revision.formal_input);
  S.source_composition.source_candidate_interface=cp(S.source_interface);
  S.source_composition.old_function_moves=7;
  S.source_composition.pure_math_component=cp(S.pure_math_component);
  S.source_composition.pure_math_group_revision=cp(S.pure_math_group_revision);
  const fma=K.moves.find(m=>m.name==="native_elu_fma64");
  need(fma&&fma.from_unit==="main_callforward_3908_v1_15"&&fma.to_unit==="main_callforward_3908_v1_61","actual complete FMA relocation is15-to61");
  S.source_composition.optional_FMA_relocation_applied=true;
  S.source_composition.FMA_relocation_provenance={name:fma.name,from_unit:fma.from_unit,to_unit:fma.to_unit,whole_body:cp(fma.identity),group:"six unchanged mathematical functions",historical_single_FMA15_to27_applied:false,historical_joint_revision_unchanged:true};
  S.scope.optional_FMA_relocation_applied=true;
  S.scope.historical_single_FMA15_to27_relocation_applied=false;
  S.scope.pure_math_whole_body_relocation_SOURCE=true;S.scope.pure_math_whole_body_relocation_qualified=false;
  S.scope.all_R4_function_bodies_and_actual_call_targets_preserved=true;
  S.required_actual_evidence=S.required_actual_evidence.map(x=>x==="main32531 and probe32538 actual ELF rows; original strict32768 boundary"?"main31700 and probe31707 actual ELF rows; original strict32768 boundary":x);
  const D=cp(S.complete_aggregate_reconstruction_descriptor);
  D.source_interface=cp(S.source_interface);D.plan_manifest=cp(S.complete_plan_manifest);
  D.plan=cp(S.complete_plan_identity);D.complete_units=cp(S.complete_units);
  S.complete_aggregate_reconstruction_descriptor=D;
  S.aggregate_reconstruction=emit("aggregate_reconstruction",prefix+"/aggregate-reconstruction.json",canon(D),S0.aggregate_reconstruction);
  const sourceRaw=canon(S),sourcePin=emit("source",prefix+"/contract.json",sourceRaw,at(prefix+"/contract.json",B.source.raw));
  const oldContract=C.match(/^CONTRACT = .*\n/m);need(!!oldContract,"whole SOURCE contract declaration");
  literal("checker",oldContract[0],"CONTRACT = "+JSON.stringify(pair(sourceRaw))+"\n","entire new SOURCE contract identity");
  tokens("checker",32570,31700,"exact new main external-call census");
  tokens("checker",32577,31707,"exact new probe external-call census");
  literal("checker","changed_units=7,whole_unchanged_units=57)","changed_units=11,whole_unchanged_units=53)","complete cumulative changed-unit population");
  literal("checker",'C["packing_strategy"]["old_function_moves"] == 1','C["packing_strategy"]["old_function_moves"] == 7',"full packing moves");
  literal("checker",'"strict64 physical inputs, one intact original-body move, and independent strategy"','"strict64 physical inputs, seven intact original-body moves, and independent strategy"',"packing label");
  literal("checker",'and I["joint_revision"] == C["joint_revision"]\n','and I["joint_revision"] == C["joint_revision"]\n         and I["pure_math_group_revision"] == C["pure_math_group_revision"]\n',"whole relocation interface revision");
  literal("checker",'and I["old_function_moves"] == 1','and I["old_function_moves"] == 7',"interface moves");
  literal("checker",'and plan["old_function_moves"] == 1','and plan["old_function_moves"] == 7',"plan moves");
  literal("checker",'    component = decode(bind(C["canonical_component"]))\n    L.validate_joint_sources',
   '    component = decode(bind(C["canonical_component"]))\n    need(C["pure_math_component"] == L.PURE_MATH_AUTHORED\n         and C["pure_math_group_revision"] == L.PURE_MATH_REVISION,\n         "exact whole mathematical relocation SOURCE dependency")\n    L.validate_pure_math_sources(component,bind(C["pure_math_component"]))\n    L.validate_joint_sources',"whole authored relocation bound before source and old lineage");
  literal("checker",'sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 57',
   'sum(r["original"] == r["current"] for r in value["complete_new_unit_inverses"]) == 53',"whole report inverse population");
  literal("checker",'sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 57,\n             "exact seven changed and57 unchanged scalar-parent whole units"',
   'sum(r["before"] == r["after"] for r in inverse["complete_unit_inverses"]) == 53,\n             "exact eleven changed and53 unchanged scalar-parent whole units"',"run exact inverse population");
  const checkerPin=emit("source_checker",prefix+"/check_source.py",C,at(prefix+"/check_source.py",B.checker.raw));
  need(eq(S.source,S0.source)&&eq(S.complete_source_identity,S0.complete_source_identity),"complete aggregate identities unchanged");
  need(eq(S.limits,S0.limits)&&eq(S.qualification,S0.qualification),"all hard caps and absence of qualification retained");
  need(eq(S.lineage_controls,S0.lineage_controls)&&eq(S.typed_calls,S0.typed_calls)&&eq(S.SSA,S0.SSA)&&eq(S.structure,S0.structure),"original actual structural and finite controls unchanged");
  for(const role of ["lineage","checker"]){
   let current=target(role);
   for(const e of edits.filter(e=>e.role===role).slice().reverse()){
    need(current.slice(e.offset,e.offset+e.after.length)===e.after,"entire inverse literal "+e.role+"/"+e.label);
    current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);
   }
   need(current===B[role].raw,"whole original "+role+" restored byte-for-byte");
  }
  return {schema:"heptatorch.pure-math-canonical-source-consumers.v1",status:"SOURCE_CANDIDATE_ACTUAL_CPYTHON_NATIVE_PENDING",
   checks:checks.length,complete_checks:checks,files,complete_text_edits:edits,
   main:cp(M.metadata.complete_counts),probe:cp(M.metadata.qualification),cumulative_inverse:{replacements:12,exact_edits:26,additions:0,moves:7},
   source:sourcePin,checker:checkerPin,lineage:lineagePin,interface:M.interface.pin,
   complete_plan_manifest:planManifestPin,complete_plan:pin(M.plan.pin),
   new_actual_source_dependency:cp(S.pure_math_component),existing_lineage_controls:17,existing_descriptor_controls:8,
   actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,complete_graph_rerun:false};
 }
 return Object.freeze({run});
}