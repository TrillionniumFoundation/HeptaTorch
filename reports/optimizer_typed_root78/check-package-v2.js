function reviewRoot78TypedPackageV2(C, parentC, parsedOriginal, readRaw, U, G, S) {
"use strict";
const checks=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
const support = {rng03:"tensor_rng_frozen03",owners:"tensor_generator_owners01"};
need(parsedOriginal.length===64&&C.complete_units.length===64,"complete64 units");
const parsed=parsedOriginal.map((p,i)=>{
const row=C.complete_units[i];
need(p.name===(support[row.name]||row.name),"exact source header and canonical unit mapping "+row.name);
need(p.identity.bytes===row.bytes&&p.identity.sha256===row.sha256,"complete parsed unit identity "+row.name);
return {...p,name:row.name};
});
const graph=S.graph(parsed);
need(graph.complete_core_definitions.length===3924&&graph.all_calls===43729&&graph.external_calls===32639,"complete3924 graph exact calls");
need(parsed.reduce((a,p)=>a+p.rows.filter(r=>!r.external).length,0)===3952&&parsed.reduce((a,p)=>a+p.exports.length,0)===3935,"all native definitions and exports");
for(const p of parsed.filter(x=>!Object.hasOwn(support,x.name)))
need(p.rows.filter(r=>!r.external).length<=65&&p.blocks<=1000&&p.instructions<=3600,"unchanged packing caps "+p.name);
let at=0;
const aggregate=C.aggregate_parts.map((p,i)=>{
need(Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256","exact typed aggregate part metadata schema "+i);
need(p.path==="tools/current_runtime/main3908_optimizer_typed_state_v1/source/runtime.part-"+String(i).padStart(3,"0")+".hepta","ordered physical aggregate filename "+i);
const raw=readRaw(p),identity=U.identity(raw);
need(G(raw)===p.blob_sha&&identity.bytes===p.bytes&&identity.sha256===p.sha256,"whole physical aggregate identity "+i);
need(raw.length===p.bytes&&!/[^\x00-\x7f]/.test(raw),"complete ASCII aggregate part "+i);
at+=p.bytes;return raw;
}).join("");
need(at===C.source.bytes,"all declared physical bytes consumed in array order");
const aggregateIdentity=U.identity(aggregate);
need(aggregateIdentity.bytes===C.source.bytes&&aggregateIdentity.sha256===C.source.sha256,"exact aggregate source identity from parts");
const aggregateRows=new Map();
const header=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(aggregate);
need(!!header,"full aggregate envelope");
let offset=header[0].length;
while(offset<aggregate.length){
const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(aggregate.slice(offset));
need(!!h&&!aggregateRows.has(h[1]),"unique aggregate function at "+offset);
const end=aggregate.indexOf("\nend\n",offset);need(end>=offset,"complete aggregate function end "+h[1]);
aggregateRows.set(h[1],aggregate.slice(offset,end+5));offset=end+5;
}
need(aggregateRows.size===3924,"all3924 aggregate definitions");
for(let i=0;i<parsed.length;i++){
const p=parsed[i],raw=readRaw(C.complete_units[i]);
if(Object.hasOwn(support,p.name))continue;
for(const row of p.rows.filter(r=>!r.external))
need(aggregateRows.get(row.name)===S.body(raw,row),"whole aggregate-unit definition "+row.name);
}
const parent=new Map(parentC.complete_units.map(p=>[p.name,p]));
const changed=C.complete_units.filter(p=>{
const old=parent.get(p.name);need(!!old,"original unit retained "+p.name);return old.blob_sha!==p.blob_sha;
});
need(changed.length===1,"one changed and63 unchanged whole units");
for(const name of Object.keys(support)){
const row=C.complete_units.find(p=>p.name===name),old=parent.get(name);
need(row.blob_sha===old.blob_sha&&row.bytes===old.bytes&&row.sha256===old.sha256,"whole support body unchanged "+name);
}
const manifest=JSON.parse(readRaw(C.complete_plan_manifest));let planOffset=0;
const planRaw=manifest.ordered_parts.map((p,i)=>{
need(p.ordinal===i&&p.offset===planOffset,"ordered complete plan part "+i);
planOffset+=p.bytes;return readRaw(p);
}).join("");
const planIdentity={blob_sha:G(planRaw),...U.identity(planRaw)};
need(planIdentity.blob_sha===manifest.logical_output.blob_sha&&planIdentity.bytes===manifest.logical_output.bytes&&planIdentity.sha256===manifest.logical_output.sha256,"whole plan identity without aggregate GET");
const plan=JSON.parse(planRaw);
return {schema:"heptatorch.root78.typed-optimizer.complete-package-source-review.v1",status:"PASS_SOURCE_ONLY",checks,check_count:checks.length,complete_graph:graph,complete_counts:C.complete_counts,unchanged_limits:C.limits,aggregate_identity:aggregateIdentity,complete_plan_identity:planIdentity,complete_plan_keys:Object.keys(plan),changed_units:changed,support_canonical_names:support,actual_CPython:false,actual_native:false,actual_Torch:false,compiler_limits_changed:false,core_export_predicate_weakened:false};
}