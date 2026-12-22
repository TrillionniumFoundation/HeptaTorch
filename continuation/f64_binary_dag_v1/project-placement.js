function project(U,T,P,C,parsed,sourcePin,manifestPin,planPin,candidatePin){
const homes=new Map(P.complete_provider_ABIs.map(r=>[r.name,r.unit]));for(const a of C.additions)homes.set(a.name,a.to_unit);for(const r of C.replacements)homes.set(r.name,r.to_unit);
const units={},rows={},edges=new Map(P.unit_roster.map(u=>[u.name,new Set()]));
for(const n of ["48","49","52"]){
 const old=parsed[n],unit=old.name;
 const defs=old.rows.filter(r=>!r.external).filter(r=>!C.replacements.some(x=>x.name===r.name&&x.to_unit!==unit)).map(r=>{const x=C.replacements.find(x=>x.name===r.name);return x?T.parse("hia-asm.v1 hepta.hia.program.v8 finite\n"+x.after,false).rows[0]:r;});
 for(const r of C.replacements.filter(r=>r.to_unit===unit&&r.from_unit!==unit))defs.push(T.parse("hia-asm.v1 hepta.hia.program.v8 finite\n"+r.after,false).rows[0]);
 for(const a of C.additions.filter(a=>a.to_unit===unit))defs.push(T.parse("hia-asm.v1 hepta.hia.program.v8 finite\n"+a.body,false).rows[0]);
 const local=new Set(defs.map(r=>r.name)),imports=new Set(old.rows.filter(r=>r.external&&!local.has(r.name)).map(r=>r.name));
 for(const r of defs)for(const c of r.calls){if(!local.has(c)&&!homes.has(c))throw Error("missing global provider "+c);if(!local.has(c))imports.add(c);}
 let instructions=0,blocks=0,calls=0,external=0;for(const r of defs){instructions+=r.instructions;blocks+=r.blocks;calls+=r.calls.length;external+=r.calls.filter(c=>!local.has(c)).length;}
 const visited=new Set(),visiting=new Set(),order=[];function visit(name){if(visited.has(name))return;if(visiting.has(name))throw Error("local cycle "+unit+"/"+name);visiting.add(name);for(const c of defs.find(d=>d.name===name).calls)if(local.has(c))visit(c);visiting.delete(name);visited.add(name);order.push(name);}for(const r of defs)visit(r.name);
 if(defs.length+imports.size>256||instructions>8192||blocks>2560||defs.some(r=>r.blocks>256))throw Error("unit cap "+unit);
 rows[unit]={definitions:defs.map(r=>({name:r.name,ABI:r.ABI,calls:r.calls,blocks:r.blocks,instructions:r.instructions})),imports:[...imports],definition_order:order};
 units[n]={name:unit,old:{definitions:old.rows.filter(r=>!r.external).length,signatures:old.rows.length,blocks:old.blocks,instructions:old.instructions,calls:old.calls,external:old.external_calls},after:{definitions:defs.length,signatures:defs.length+imports.size,blocks,instructions,calls,external},new_imports:[...imports].filter(x=>!old.rows.some(r=>r.external&&r.name===x)),removed_imports:old.rows.filter(r=>r.external&&!imports.has(r.name)).map(r=>r.name)};
}
for(const u of P.unit_roster){const imports=rows[u.name]?.imports||u.imports.map(i=>i.name);for(const name of imports){const home=homes.get(name);if(!home)throw Error("unknown import "+name);if(home!==u.name)edges.get(u.name).add(home);}}
const done=new Set(),active=[],order=[];function walk(name){if(done.has(name))return;if(active.includes(name))throw Error("module cycle "+active.concat(name).join(" -> "));active.push(name);for(const dep of edges.get(name))walk(dep);active.pop();done.add(name);order.push(name);}for(const u of P.unit_roster)walk(u.name);
const delta=Object.values(units).reduce((a,u)=>({calls:a.calls+u.after.calls-u.old.calls,external:a.external+u.after.external-u.old.external}),{calls:0,external:0});
const result={schema:"heptatorch.f64-binary-dag.finite-placement-projection.v1",status:"PASS_THREE_UNIT_AND_METADATA_DAG_PROJECTION_NOT_FULL_IMAGE",source_contract:sourcePin,physical_plan_manifest:manifestPin,complete_logical_plan:planPin,candidate:candidatePin,units,delta,main_projection:{calls:45255+delta.calls,external:32570+delta.external},probe_projection:{calls:45263+delta.calls,external:32577+delta.external},strict_external_cap:32768,full_provider_metadata_module_DAG:order,move:{name:"f64binaryad_backward",before_provider:"main_callforward_3908_v1_48",after_provider:"main_callforward_3908_v1_49",all_old_external_declarations:P.unit_roster.filter(u=>u.imports.some(i=>i.name==="f64binaryad_backward")).map(u=>u.name),old48_self_calls:parsed["48"].rows.filter(r=>!r.external&&r.calls.includes("f64binaryad_backward")).map(r=>r.name)},actual_full_graph_rerun:false,actual_compiler:false,actual_native:false};
if(result.probe_projection.external>=32768)throw Error("external cap");return{result,rows};
}
