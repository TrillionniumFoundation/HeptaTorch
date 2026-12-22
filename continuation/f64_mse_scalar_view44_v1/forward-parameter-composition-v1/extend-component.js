"use strict";
function createForwardParameterPlacement(U,T){
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 const check=(v,m)=>{if(!v)throw Error("forward/Parameter component: "+m);};
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 function derive(parentRaw,forwardRaw,parameterRaw,currentContractRaw){
  check(same(U.identity(parentRaw),{blob_sha:"f991d7539adbf74bde3f3836bff03b9e0109a6ca",bytes:479469,sha256:"ecdd4b026b0b2fc8372d504659fbe296694d93d2e8d64d56aff1f18ef3fa5f13"}),"whole current placement");
  check(same(U.identity(forwardRaw),{blob_sha:"95bb5f2c629934001e0b211c5141eb719bf6c2c6",bytes:21275,sha256:"ac54ba07737a70813e76a8c1aac91384e561b6c641cab9b1c593886110b243c6"}),"whole authored forward component");
  check(same(U.identity(parameterRaw),{blob_sha:"c77120546975275c0c7d690701a4b2e2bc748a6d",bytes:10828,sha256:"233f9a36127498badfec1536caaf03dcb719dd8959b849e07f6a4478946f337d"}),"whole authored Parameter component");
  check(same(U.identity(currentContractRaw),{blob_sha:"e50be32a84dd75cee475de34595d56c002b41570",bytes:119398,sha256:"603abbc79deaa42f108fd714490d157b71c544eb3627af83418918bb8f7f3097"}),"whole current SOURCE contract");
  const K=JSON.parse(parentRaw),F=JSON.parse(forwardRaw),D=JSON.parse(parameterRaw),C=JSON.parse(currentContractRaw);
  check(encode(K)===parentRaw,"complete original placement serialization");
  check(F.replacements.length===1&&F.additions.length===0&&F.moves.length===0&&D.changes.length===1&&D.added_functions.length===0&&D.removed_functions.length===0&&D.function_count_delta===0,"two replacements only");
  const f=F.replacements[0],d=D.changes[0];
  check(f.name==="unifiedhalf2876_previous_command_argument"&&d.name==="rankndetach3227_previous_detach","exact actual functions");
  const authored=[
   {name:f.name,unit:f.unit_name,source_unit:f.unit_before,source_range:f.before_range,before:f.before,after:f.after,edits:f.edits},
   {name:d.name,unit:d.unit,source_unit:D.baseline.complete_unit,source_range:[d.range.start,d.range.end],before:d.complete_before,after:d.complete_after,edits:d.edits}
  ];
  for(const a of authored){
   check(!K.body_map[a.name]&&a.edits.length===1&&C.complete_units.some(p=>p.name===a.unit&&same(p,a.source_unit)),"whole before provider and unique edit "+a.name);
   let value=a.before;const edits=[];
   for(const e of a.edits){
    check(value.split(e.before).length===2,"unique forward fragment "+a.name);
    edits.push({offset:value.indexOf(e.before),before:e.before,after:e.after,before_identity:U.identity(e.before),after_identity:U.identity(e.after)});
    value=value.replace(e.before,e.after);
   }
   check(value===a.after,"entire authored after "+a.name);
   for(const e of edits.slice().reverse()){check(value.split(e.after).length===2,"unique inverse "+a.name);value=value.replace(e.after,e.before);}
   check(value===a.before,"entire authored inverse "+a.name);
   const parse=raw=>T.parse("hia-asm.v1 hepta.hia.program.v8 component\n"+raw,false).rows;
   const before=parse(a.before),after=parse(a.after);
   check(before.length===1&&after.length===1&&before[0].name===a.name&&after[0].name===a.name&&encode(before[0].ABI)===encode(after[0].ABI),"whole unchanged actual ABI "+a.name);
   K.replacements.push({name:a.name,unit:a.unit,source_unit:a.source_unit,source_range:a.source_range,before:a.before,after:a.after,before_identity:U.identity(a.before),after_identity:U.identity(a.after),edits,ABI:before[0].ABI});
   K.body_map[a.name]=a.after;
  }
  const names=authored.map(r=>r.name),path="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/";
  K.forward_parameter_revision={
   schema:"heptatorch.view44.forward16-17-parameter-detach.corrective-revision.v1",
   published_parent_commit:"a375aac656b46d61963e5279f89e0b099be7c804",
   current_published_source_contract:{path:path+"contract.json",...U.identity(currentContractRaw)},
   current_published_source:C.complete_source_identity,
   current_published_source_interface:C.source_interface,
   current_published_units:C.complete_units,
   replacements:names,additions:[],new_moves:[],
   changed_current_units:["main_callforward_3908_v1_33","main_callforward_3908_v1_49"],
   unchanged_current_functions:4031,whole_unchanged_current_units:62,
   required_new_external_declarations:F.required_new_external_declarations,
   exact_edits:2,qualification_transferred:false,
   prior_five_corrective_bodies_preserved:K.replacements.slice(1,6).map(r=>({name:r.name,identity:r.after_identity})),
   view50_51_and_fixed1118_unchanged:true
  };
  K.forward_parameter_component_sources=[
   {pin:{path:"tools/current_runtime/main3908_f64_forward_admission_v1/function-component.json",...U.identity(forwardRaw)},complete_raw:forwardRaw},
   {pin:{path:"tools/current_runtime/main3908_f64_parameter_detach_v1/component.json",...U.identity(parameterRaw)},complete_raw:parameterRaw}
  ];
  K.complete_forward_parameter_inverse={
   placement_before:{path:path+"placement-component.json",...U.identity(parentRaw)},
   original_replacement_count:6,added_body_map_keys:names,
   removed_keys:["forward_parameter_revision","forward_parameter_component_sources","complete_forward_parameter_inverse"]
  };
  const restored=JSON.parse(encode(K));
  restored.replacements=restored.replacements.slice(0,6);
  for(const name of names)delete restored.body_map[name];
  for(const key of K.complete_forward_parameter_inverse.removed_keys)delete restored[key];
  check(encode(restored)===parentRaw,"entire current placement restored exactly without another checker ancestor");
  return K;
 }
 return Object.freeze({derive});
}
