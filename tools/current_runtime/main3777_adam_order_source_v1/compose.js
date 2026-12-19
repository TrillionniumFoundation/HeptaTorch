function composeMain3777AdamOrder(input,I) {
"use strict";
const parentPin={bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"};
const factsPin={bytes:1943014,sha256:"9570329c53bd8da918fad96c6c49a3cfe6d6927fdae13f5dd191717d35c920c3"};
const planPin={bytes:1093944,sha256:"abb89dffc7bfcbdb64a444b1b93706b8a133ad9ab7b31ed1f82f5b9a7bf88888"};
const lockPin={bytes:1242,sha256:"420db66be943f4bc4b2bf7b0fbb2c57440e318e2d64f9db9360125ab7948ac44"};
const names=["owned_adam_element","owned_amsgrad_element4"],checks=[];
const need=(v,label)=>{if(!v)throw Error("main3777 Adam order: "+label);checks.push({label,passed:true});};
const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
const pin=(raw,want,label)=>need(typeof raw==="string"&&same(I.identity(raw),want),label);
const occurrences=(text,part)=>text.split(part).length-1;
const definitions=raw=>{const list=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\(/gm)],map={};for(let i=0;i<list.length;i++){const m=list[i];need(!Object.hasOwn(map,m[1]),"unique core definition "+m[1]);map[m[1]]=raw.slice(m.index,list[i+1]?.index??raw.length);}return{order:list.map(m=>m[1]),map};};
pin(input.parent,parentPin,"complete fixed3777 parent");
pin(input.facts_raw,factsPin,"complete original actual body facts");
pin(input.plan_raw,planPin,"complete original63-unit source plan");
need(/^[\x00-\x7f]*$/.test(input.parent),"complete ASCII parent byte offsets");
const facts=JSON.parse(input.facts_raw),plan=JSON.parse(input.plan_raw),patch=input.patch_files;
pin(patch["source-lock.json"],lockPin,"complete original nine-file patch lock");
const lock=JSON.parse(patch["source-lock.json"]);
need(lock.schema==="heptatorch.adam-addcdiv-order3700.patch-lock.v1","unchanged historical patch lock schema");
const patchPaths=Object.keys(patch).sort(),expectedPaths=[...Object.keys(lock.files),"source-lock.json"].sort();
need(JSON.stringify(patchPaths)===JSON.stringify(expectedPaths)&&patchPaths.length===9,"all nine complete historical patch files");
for(const [path,want]of Object.entries(lock.files))pin(patch[path],want,"entire historical patch input "+path);
const contract=JSON.parse(patch["contract.json"]),derivations=JSON.parse(patch["derivations.json"]);
need(JSON.stringify(contract.changed_functions)===JSON.stringify(names)&&contract.added_functions.length===0,"original exact two-function patch population");
need(contract.functions===3700&&contract.complete_common3700_admission_required===true,"original3700 patch scope retained; no old full-runtime qualification transferred");
const before=definitions(input.parent);
need(before.order.length===3777&&facts.core.length===3777,"all3777 current functions");
let candidate=input.parent,unit=input.unit38;
pin(unit,plan.unit_roster[39].source,"entire original group38 source");
need(plan.unit_roster[39].name==="main_saved6_3777_v1_38","fixed affected original unit");
const changed=[];
for(const name of names) {
 const old=patch["original/"+name+".hepta"],next=patch["changed/"+name+".hepta"],d=derivations[name];
 need(before.map[name]===old,"whole current body equals original patch prerequisite "+name);
 need(occurrences(candidate,old)===1&&occurrences(unit,old)===1,"unique complete body in runtime and unit "+name);
 pin(old,d.original,"complete original body "+name);pin(next,d.derived,"complete replacement body "+name);
 need(old.split("\n")[0]===next.split("\n")[0]&&next.endsWith("end\n"),"whole ABI unchanged "+name);
 need(d.changes.length===5&&d.complete_original_file_inverse===true,"exact five recorded edits "+name);
 let body=old;for(const e of d.changes){need(e.count===1&&occurrences(body,e.before)===1,"single complete forward edit "+name+"/"+e.label);body=body.replace(e.before,e.after);}
 need(body===next,"entire five-edit candidate "+name);
 let inverse=next;for(const e of [...d.changes].reverse()){need(occurrences(inverse,e.after)===1,"single complete inverse edit "+name+"/"+e.label);inverse=inverse.replace(e.after,e.before);}
 need(inverse===old,"whole original body inverse "+name);
 need(old.split("  v42:u64 =")[0]===next.split("  v42:u64 =")[0],"complete original gradient and moment prefix "+name);
 candidate=candidate.replace(old,next);unit=unit.replace(old,next);
 changed.push({name,original:I.identity(old),candidate:I.identity(next),complete_forward:true,complete_inverse:true});
}
const after=definitions(candidate);
need(JSON.stringify(before.order)===JSON.stringify(after.order),"entire original3777 order retained");
const bodyRows=[];
for(let i=0;i<before.order.length;i++){
 const name=before.order[i],a=before.map[name],b=after.map[name],wanted=facts.core[i];
 need(wanted.name===name&&wanted.ordinal===i&&same(I.identity(a),wanted.body),"each original complete fact "+name);
 const changedHere=names.includes(name);
 need(changedHere?b===patch["changed/"+name+".hepta"]:a===b,"complete current body scope "+name);
 need(a.split("\n")[0]===b.split("\n")[0],"unchanged full function ABI "+name);
 bodyRows.push({name,ordinal:i,original:I.identity(a),candidate:I.identity(b),changed:changedHere,complete_equal:!changedHere});
}
let inverse=candidate,inverseUnit=unit;
for(const name of [...names].reverse()){
 const old=patch["original/"+name+".hepta"],next=patch["changed/"+name+".hepta"];
 need(occurrences(inverse,next)===1&&occurrences(inverseUnit,next)===1,"unique complete runtime/unit inverse "+name);
 inverse=inverse.replace(next,old);inverseUnit=inverseUnit.replace(next,old);
}
need(inverse===input.parent&&inverseUnit===input.unit38,"both complete runtime and unit byte inverses");
const providers=new Map(facts.core.map(f=>[f.name,f.ABI[0].length]));
const external=new Set();
for(const s of facts.support)if(s.name==="rng03")for(const n of s.exports){const d=s.definitions.find(x=>x.name===n);need(!!d,"complete exported support definition "+n);providers.set(n,d.ABI[0].length);external.add(n);}
const graph={},newFacts=JSON.parse(input.facts_raw),oldCalls=facts.core.reduce((s,r)=>s+r.call_sites,0);
let newCalls=0;
for(const fact of newFacts.core){
 const name=fact.name,body=after.map[name],matches=[...body.matchAll(/ = call\(([^)\n]*)\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"\}/g)];
 need(matches.length===occurrences(body," = call("),"every entire call instruction "+name);
 const counts={};
 for(const m of matches){const argc=m[1]?m[1].split(",").length:0;need(providers.has(m[2])&&providers.get(m[2])===argc,"current whole-call provider and arity "+name+" -> "+m[2]);counts[m[2]]=(counts[m[2]]??0)+1;}
 graph[name]=Object.keys(counts).sort();
 fact.body=I.identity(body);fact.instructions=occurrences(body," = ");fact.blocks=[...body.matchAll(/^block /gm)].length;
 fact.calls=Object.entries(counts).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);fact.call_sites=matches.length;newCalls+=matches.length;
 if(!names.includes(name))need(JSON.stringify(fact)===JSON.stringify(facts.core[fact.ordinal]),"every unmodified complete fact "+name);
}
need(newCalls===oldCalls+2,"exact two additional core calls");
const visited=new Set(),active=new Set(),topology=[];
function visit(name){if(external.has(name))return;need(Object.hasOwn(graph,name)&&!active.has(name),"acyclic current call graph "+name);if(visited.has(name))return;active.add(name);for(const called of graph[name])visit(called);active.delete(name);visited.add(name);topology.push(name);}
for(const name of before.order)visit(name);
need(JSON.stringify(topology)===JSON.stringify(plan.whole_original_topological_function_order),"entire original topological order retained");
const groups=plan.complete_grouping.complete_groups,assignment=new Map();
for(let i=0;i<groups.length;i++)for(const n of groups[i]){need(!assignment.has(n),"single original group assignment "+n);assignment.set(n,i);}
need(assignment.size===3777&&groups.length===61,"complete original61 groups preserved");
for(const name of before.order)for(const called of graph[name])need(external.has(called)||assignment.get(called)<=assignment.get(name),"every current dependency uses admitted earlier unit "+name+" -> "+called);
for(const name of names)need(assignment.get(name)===38,"both changed bodies occupy only group38 "+name);
const currentInstructions=[...candidate.matchAll(/ = /g)].length,currentBlocks=[...candidate.matchAll(/^block /gm)].length;
need(currentInstructions===171458&&currentBlocks===40065,"exact current instruction and block census");
newFacts.source=I.identity(candidate);newFacts.aggregate={functions:3777,blocks:currentBlocks,instructions:currentInstructions};
const sourcePin=I.identity(candidate),unitPin=I.identity(unit);
need(sourcePin.bytes===parentPin.bytes+168&&unitPin.bytes===plan.unit_roster[39].source.bytes+168,"exact two84-byte additions");
const unitRows=JSON.parse(JSON.stringify(plan.unit_roster));unitRows[39].source=unitPin;unitRows[39].instructions+=2;
need(unitRows[39].instructions===3090&&unitRows[39].functions===65&&unitRows[39].blocks===702&&unitRows[39].signatures===203,"unchanged original unit packing bounds");
for(const n of ["negf","addf","subf"])need(Object.hasOwn(unitRows[39].imports,n),"existing original import ABI "+n);
const manifest=JSON.parse(JSON.stringify(plan.manifest));manifest.name="main3777-adam-order-v1";manifest.runtime.sha256=sourcePin.sha256;manifest.runtime.instructions=currentInstructions;manifest.units[39].sha256=unitPin.sha256;
const expectedUnits=plan.unit_roster.map((r,i)=>({name:r.name,path:r.path,source:i===39?unitPin:r.source,changed:i===39}));
const report={schema:"heptatorch.main3777-adam-order.complete-source-composition.v1",status:"PASS_EXACT_TWO_BODY_COMPOSITION_AND_FULL_SOURCE_GRAPH_ONLY",parent:parentPin,source:sourcePin,functions:3777,changed_functions:names,unchanged_functions:3775,complete_body_checks:bodyRows,complete_changes:changed,blocks:currentBlocks,instructions:currentInstructions,whole_runtime_inverse:true,whole_unit_inverse:true,whole_original_topological_order_equal:true,core_call_sites_before:oldCalls,core_call_sites_after:newCalls,complete_module_call_sites:plan.source_call_prediction.all_calls+2,predicted_external_call_sites:plan.source_call_prediction.external_calls+2,old_strict_32768_prediction_accepted:false,original_unit_count:63,changed_unit_count:1,unchanged_unit_count:62,complete_unit_roster:expectedUnits,Owner_source:plan.unit_roster[62].source,original_patch_contract:contract,same_reference_cases:16,same_reference_cycles:128,same_reference_snapshots:3104,original_limits_unchanged:true,complete_source_checks:checks.length,Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_ACTUAL_NEW_SOURCE_BUILD_AND_ADAM16_REQUIRED"};
return{complete_source:candidate,complete_unit38:unit,complete_facts:newFacts,complete_manifest:manifest,complete_unit_roster:unitRows,complete_topological_order:topology,complete_report:report};
}