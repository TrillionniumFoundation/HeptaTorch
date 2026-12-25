async function prepareFourComponentSourceInput(IO,H,plan){
 "use strict";
 const clone=x=>JSON.parse(JSON.stringify(x)),id=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const same=(a,b)=>JSON.stringify(id(a))===JSON.stringify(id(b));
 const need=(x,m)=>{if(!x)throw Error("four-component input: "+m);};
 async function read(pin){const raw=await IO.read(pin);need(same(H.identity(raw),pin),"whole fixed identity "+pin.path);return JSON.parse(raw);}
 const I=await read(plan.parent.input),D=await read(plan.parent.derivation);
 need(Object.keys(I.source82).length===82&&Object.keys(I.client14).length===14&&I.files.length===843,"fixed parent82/client14/runtime843");
 need(I.program.blob_sha==="5012e8c603ad20c51630bba4ea1c6d50bce9e1b0"&&same(I.derivation,plan.parent.derivation),"fixed parent program and derivation");
 const E=await read(plan.authorities.original_export_manifest),R=await read(D.published_after_runtime_carrier);
 const ND=await read(plan.components.nll.derivation),AD=await read(plan.components.affine.derivation);
 function physical(path,v){
  const whole=I.files.find(p=>same(p,v));if(whole)return {kind:"whole",pin:whole};
  if(path==="tools/current_runtime/source/runtime.hepta"){
   need(same(R.original,v),"complete current runtime parts");
   return {kind:"parts",manifest:D.published_after_runtime_carrier,parts:R.parts.map(x=>({ordinal:x.ordinal,byte_offset:x.byte_offset,pin:x.pin}))};
  }
  const entry=E.domains.parent82[path];need(entry&&same(entry.original,v),"fixed original logical carrier "+path);
  return {kind:"parts",manifest:plan.authorities.original_export_manifest,parts:entry.parts.map((x,ordinal)=>{
   const p=I.files.find(z=>same(z,x));need(p,"declared physical part");return {ordinal,byte_offset:x.offset,pin:p};
  })};
 }
 const source82=Object.entries(I.source82).map(([path,identity])=>({path,identity,physical:physical(path,identity)}));
 const client14=Object.entries(I.client14).map(([path,identity])=>({path,identity,physical:physical(path,identity)}));
 for(const r of [...source82,...client14]){
  if(r.physical.kind==="whole")need(r.physical.pin.bytes<=1048576,"bounded whole carrier");
  else {let at=0;for(const [n,p]of r.physical.parts.entries()){
   need(p.ordinal===n&&p.byte_offset===at&&Number.isSafeInteger(p.pin.bytes)&&p.pin.bytes>=0&&p.pin.bytes<=1048576,"bounded complete part sequence");at+=p.pin.bytes;
  }need(at===r.identity.bytes,"complete logical part length");}
 }
 const builder=I.files.find(p=>p.blob_sha==="75f3101e540c4ea23386a9810b0a5f86e5a6b61a");need(builder,"fixed builder identity");
 return {
  schema:"heptatorch.four-fixed-components-complete-source-construction-input.v1",
  namespace:plan.namespace,profile:plan.profile,manifest_name_suffix:plan.manifest_name_suffix,
  scope:"Pure SOURCE construction; no prior CLOSED entry or production/native invocation.",
  parent:{...clone(plan.parent),program:I.program,graph:D.complete_static_call_graphs.after,runtime:I.source_runtime,counts:I.source_counts},
  components:clone(plan.components),
  authorities:{...clone(plan.authorities),builder,stack_inspector:D.original_stack_inspector,original_object_contract:D.original_object_contract},
  source82,client14,original14_limits:I.original14_limits,
  expected_final_units:{
   "tools/current_runtime/source/units/scan3920v1_19.hepta":AD.complete_units.after,
   "tools/current_runtime/source/units/alpha_view_partition_r40_v1_extra_1.hepta":ND.complete_source_files["after/units/alpha_view_partition_r40_v1_extra_1.hepta"]
  },
  expected_new_helpers:clone(plan.expected_new_helpers),expected_changed_functions:clone(plan.expected_changed_functions),
  output_part_bytes:400000,expected_after_runtime:null,expected_after_counts:null,
  original_parent_dependency_descriptors_to_retain:843,
  retained68_are_preserved_descriptors_not_new_toolchain_reads:true,
  physical_stack_frames_and_longest_pending:true,
  actual_CPython_executed:false,actual_native_executed:false,qualification_transferred:false
 };
}
