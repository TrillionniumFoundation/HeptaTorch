function reviewLinear3924NativeInterfaces(R,C,U){
"use strict";
const {need,same,pin,contains}=C,cut=JSON.parse(R.native_source_cut),manifest=JSON.parse(R.plan_manifest);
need(manifest.ordered_parts.length===4&&manifest.logical_output.git_blob_created===false,"use four physical plan parts; logical aggregate is not fetched");
let planRaw="";
for(let i=0;i<manifest.ordered_parts.length;i++){const p=manifest.ordered_parts[i];need(p.ordinal===i&&p.bytes<=700000,"ordered bounded plan part "+i);pin(R["plan_part/"+i],p,"whole plan part "+i);planRaw+=R["plan_part/"+i];}
pin(planRaw,manifest.logical_output,"complete reconstructed native plan");
const P=JSON.parse(planRaw);
same(cut.full_plan_identity,manifest.logical_output,"cut exact full plan including logical-only status");
need(P.unit_roster.length===64&&P.unit_storage_receipts.length===64&&P.complete_function_count===3924&&P.total_native_defined_functions===3952,"full original64/3924 plus28 support population");
need(P.total_call_sites===43728&&P.predicted_external_call_sites===32638,"own3924 full plan call census");
need(P.native_executed===false&&P.compiler_executed===false&&P.linker_executed===false,"plan preserves SOURCE execution boundary");
same(P.unchanged_original_packing_limits,{blocks:1000,functions:65,instructions:3600},"unchanged full packing limits");
need(P.unchanged_original_builder_limits.functions===256&&P.unchanged_original_builder_limits.instructions===8192&&P.unchanged_original_builder_limits.objects===64,"unchanged actual builder bounds");
const units=new Map(),global=new Map(),deps={};
for(let i=0;i<P.unit_roster.length;i++){
 const r=P.unit_roster[i],s=P.unit_storage_receipts[i];
 need(!units.has(r.name)&&s.name===r.name&&s.path===r.path,"ordered unique unit/storage "+i);
 same(r.source,{bytes:s.bytes,sha256:s.sha256},"whole plan unit source "+r.name);
 need(r.functions<=65&&r.signatures<=256&&r.blocks<=1000&&r.instructions<=3600&&r.source.bytes<=1048576,"all retained source/compiler/packing caps "+r.name);
 need(r.complete_defined_function_order.length===r.functions&&new Set(r.complete_defined_function_order).size===r.functions,"complete function roster "+r.name);
 need(r.exports.every(n=>r.complete_defined_function_order.includes(n))&&new Set(r.exports).size===r.exports.length,"complete export roots "+r.name);
 units.set(r.name,r);
 for(const n of r.exports){need(!global.has(n),"unique exported provider "+n);global.set(n,r.name);}
}
for(const r of P.unit_roster){
 deps[r.name]=[];
 for(const n of Object.keys(r.imports)){need(global.has(n)&&global.get(n)!==r.name,"full declared provider "+r.name+"/"+n);deps[r.name].push(global.get(n));}
 deps[r.name]=[...new Set(deps[r.name])].sort();
}
const done=new Set();
while(done.size<64){const ready=P.unit_roster.map(r=>r.name).filter(n=>!done.has(n)&&deps[n].every(d=>done.has(d)));need(ready.length>0,"retained full module DAG frontier "+done.size);for(const n of ready)done.add(n);}
const tools=new Function(R.source_tools+";return createStateCopySourceTools;")()(U),parsed=new Map(),unitProof=[];
need(cut.complete_module_sources.length===23&&cut.complete_function_bodies.length===42,"selected23 whole sources and42 whole bodies");
for(const s of cut.complete_module_sources){
 const raw=R["unit/"+s.name];pin(raw,s,"whole selected original module "+s.name);
 const p=tools.parse(raw),r=units.get(s.name);need(!!r&&p.name===(r.name==="rng03"?"tensor_rng_frozen03":r.name),"actual module parser/name including original rng03 header alias "+s.name);
 const defs=p.rows.filter(x=>!x.external),imports=p.rows.filter(x=>x.external);
 same(defs.map(x=>x.name),r.complete_defined_function_order,"all actual definitions/order "+s.name);
 same(p.exports,r.exports,"all actual exports/entry roots "+s.name);
 same([defs.length,p.rows.length,p.blocks,p.instructions],[r.functions,r.signatures,r.blocks,r.instructions],"all actual parsed source costs "+s.name);
 same(imports.map(x=>x.name).sort(),Object.keys(r.imports).sort(),"all actual import names "+s.name);
 for(const x of imports)same([x.ABI.parameters,x.ABI.results,x.ABI.effects],r.imports[x.name],"whole typed import ABI "+s.name+"/"+x.name);
 parsed.set(s.name,p);
 unitProof.push({name:s.name,identity:C.identity(raw),functions:defs.length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,calls:p.calls,external_calls:p.external_calls,all_definitions_and_exports:true});
}
const bodies={};
for(const row of cut.complete_function_bodies){
 const p=parsed.get(row.unit),r=p.rows.find(x=>x.name===row.name&&!x.external);
 need(!!r&&r.header.includes(" entry("),"real implementation header "+row.name);
 same(r,row.parsed_source_row,"full source row ABI/calls/multiplicity/order "+row.name);
 const body=tools.body(R["unit/"+row.unit],r);need(body===row.complete_body,"full exact implementation "+row.name);
 pin(body,row.complete_body_identity,"whole body identity "+row.name);bodies[row.name]=row;
}
function call(name,targets){const r=bodies[name];need(!!r,"complete selected root "+name);for(const target of targets)need(r.parsed_source_row.calls.includes(target),"native exact edge "+name+" -> "+target);}
call("linear",["valid_f32","transpose","matmul","binary","linear_bias_output_version"]);
call("rng_command",["rng_create_object","rng_clone_object","rng_drop_object","rng_object","rng_seed","rng_restore","rng_uniform_tensor"]);
call("rng_uniform_tensor",["public_f32","rng_object","rng_interval","version_can_bump","rng_load_scratch","rng_axis_order","rng_next","rng_unit32","fmaf","rng_iteration_address","put4","rng_save_scratch","bump_version"]);
call("rng_axis_order",["getw"]);call("rng_iteration_address",["getw"]);
call("rng_clone_object",["rng_object"]);call("rng_drop_object",["rng_object"]);
const uniform=bodies.rng_uniform_tensor.complete_body;
need(uniform.indexOf('"function":"version_can_bump"')<uniform.indexOf('"function":"rng_next"')&&uniform.indexOf('"function":"version_can_bump"')<uniform.indexOf('"function":"put4"'),"Version refusal precedes native draws/stores");
contains(uniform,['const() {"value":5}','const() {"value":192}','"function":"bump_version"'],"no-grad refusal, capability return, and Version commit");
need(uniform.indexOf('"function":"rng_next"')<uniform.indexOf('"function":"fmaf"')&&uniform.indexOf('"function":"fmaf"')<uniform.indexOf('"function":"put4"'),"native draw/rounded fill/store order");
contains(bodies.rng_iteration_address.complete_body,['"value":96','"value":128','"value":4',"int.rem.checked","int.div.checked"],"native logical shape/stride/F32 addressing");
contains(bodies.rng_command.complete_body,['"value":60','"value":61','"value":62','"value":63','"value":64','"value":65','"value":66','"value":68','"value":5056'],"complete original Generator command census");
const torch=JSON.parse(R.pinned_torch_sources);
need(torch.repository==="pytorch/pytorch"&&torch.commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&torch.files.length===10,"ten complete pinned upstream source files");
for(const f of torch.files)pin(f.complete_source,f,"complete upstream source "+f.role);
const byRole=Object.fromEntries(torch.files.map(f=>[f.role,f.complete_source]));
contains(byRole["torch-linear"],["kaiming_uniform_","math.sqrt(5)","uniform_","F.linear"],"original upstream Linear initialization/forward");
contains(byRole["torch-tensor-iterator"],["reorder_dimensions","should_swap","insertion sort"],"whole upstream TensorIterator iteration context");
return C.result("native_interfaces",{whole_plan:C.identity(planRaw),unit_sources:unitProof,selected_bodies:cut.complete_function_bodies.map(x=>({name:x.name,unit:x.unit,identity:x.complete_body_identity,ABI:x.parsed_source_row.ABI,calls:x.parsed_source_row.calls})),frozen_plan_population:{objects:64,core:3924,support:28,all_calls:43728,external_calls:32638,probe_external_calls:32645,strict_external_limit:32768},scope:"Reparsed23 complete original modules and42 complete selected implementation bodies. Rechecked full frozen plan population and dependency graph; did not re-emit all64 units or run compiler/SSA/native arithmetic.",actual_native_pending:true});
}
