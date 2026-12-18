function buildBool3435NativePlan(input,identity){
"use strict";
const checks={};let check_count=0;function need(v,m){if(!v)throw Error("Bool3435 native plan: "+m);checks[m]=(checks[m]??0)+1;check_count++;}
function canon(v){if(Array.isArray(v))return v.map(canon);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));return v;}
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const pretty=v=>JSON.stringify(canon(v),null,2)+"\n";
function pinned(raw,want,label){need(typeof raw==="string"&&eq(identity(raw),want),label+" full bytes");return raw;}
const parentPlanRaw=pinned(input.complete_parent_plan,{bytes:1168267,sha256:"c270a91af37ea8402378b561757e1c2d1c73de05e1f4a84c9cfdefe075e4d426"},"original affinity62 plan");
const previous=JSON.parse(parentPlanRaw);
const lock=JSON.parse(pinned(input.complete_bool_lock,{bytes:39208,sha256:"e6ca5492a70a0bd68916d5b9902db18359af871f780478e97d97022b7333c973"},"3435 composition lock"));
const wrapper=pinned(input.complete_wrapper,lock.wrapper,"complete new wrapper");
const originalPartition=pinned(input.complete_parent_partitioner,{bytes:11501,sha256:"6a801bb25836dcf9b5cad5f604310b1373da71d874f2b7338627c48c3aba513a"},"original frozen partitioner");
const builder=pinned(input.complete_original_builder,{bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},"whole original parser and source builder");
need(eq(previous.source,lock.parent)&&previous.complete_function_count===3434&&previous.units_planned===62,"exact parent source and population");
const target="rankn_i64_unary_tensor",alias="rankn_bool_bitwise_not_previous_unary_tensor",moved="rankn_i64_unary_value",logical="rankn_logical_not_common_tensor";
const limits=previous.unchanged_original_builder_limits;
const bodyMap={},headers={};
function sig(line){
 const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (?:external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n$/.exec(line);
 need(m!==null,"complete original HIA signature");
 const ps=m[2]?m[2].split(","):[],rs=m[3]?m[3].split(","):[],es=m[4]?m[4].split(","):[];
 need(ps.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x))&&ps.length<=limits.parameters&&rs.length<=limits.results&&new Set(es).size===es.length,"original ABI parameter/result/effect predicates");
 return{name:m[1],signature:[ps.map(x=>x.split(":")[1]),rs,es.sort()]};
}
function parse(raw){
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first!==null,"complete unit header");
 let at=first[0].length;const ex=/^exports\(([^\n]*)\)\n/.exec(raw.slice(at));need(ex!==null,"complete unit exports");at+=ex[0].length;
 const exports=ex[1].split(","),defs={},imports={},signatures={};need(new Set(exports).size===exports.length&&exports.every(x=>/^[A-Za-z_][A-Za-z_0-9]*$/.test(x)),"unique complete exports");
 while(at<raw.length){const end=raw.indexOf("\n",at);need(end>=0,"whole declaration line");const line=raw.slice(at,end+1),s=sig(line);need(!Object.hasOwn(signatures,s.name),"unique declaration");signatures[s.name]=s.signature;
 if(line.endsWith(" external()\n")){imports[s.name]=s.signature;at=end+1;continue;}
 const stop=raw.indexOf("\nend\n",end+1);need(stop>=0,"whole body end");const body=raw.slice(at,stop+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
 need(blocks.length>0&&blocks.length<=limits.blocks_per_function&&blocks.every(x=>!x[1]||x[1].split(",").length<=limits.parameters),"original block predicates");
 const calls=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 need(calls.length===(body.match(/ = call\(/g)||[]).length,"every call consumed");defs[s.name]=body;at=stop+5;
 }
 need(at===raw.length&&Object.keys(defs).length>0&&exports.every(n=>Object.hasOwn(defs,n)),"whole unit EOF");
 for(const[n,b]of Object.entries(defs))for(const m of b.matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g))need(Object.hasOwn(signatures,m[1]),"complete declared callee "+n+" -> "+m[1]);
 const blocks=(raw.match(/^block /gm)||[]).length,instructions=(raw.match(/ = /g)||[]).length;
 need(raw.length<=limits.source_bytes&&Object.keys(signatures).length<=limits.functions&&blocks<=limits.blocks&&instructions<=limits.instructions,"all original unit budgets");
 return{defs,imports,signatures,exports,blocks,instructions,functions:Object.keys(defs).length};
}
function fact(name,raw,p){return{name,path:"units/"+name+".hepta",source:identity(raw),functions:p.functions,signatures:Object.keys(p.signatures).length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:p.imports,complete_defined_function_order:Object.keys(p.defs)};}
const originals={};
for(const group of[30,31]){
 const wanted=previous.unit_roster[group+1],raw=pinned(input.complete_units[String(group)],wanted.source,"original group"+group),p=parse(raw);
 need(eq(fact(wanted.name,raw,p),wanted),"all original group"+group+" ABI/cost/order facts");originals[group]={raw,parsed:p};
 for(const[n,b]of Object.entries(p.defs)){need(!Object.hasOwn(bodyMap,n),"two original groups disjoint");bodyMap[n]=b;headers[n]=b.slice(0,b.indexOf("\n")+1);}
 for(const m of raw.matchAll(/^fn [^\n]* external\(\)\n/gm)){const h=sig(m[0]);if(headers[h.name])need(eq(sig(headers[h.name]).signature,h.signature),"whole inherited ABI equality");else headers[h.name]=m[0];}
}
const logicalBody=pinned(input.complete_logical_body,lock.complete_dependency_closure[logical],"complete preexisting Bool implementation");
need(sig(logicalBody.slice(0,logicalBody.indexOf("\n")+1)).name===logical,"whole original logical helper");
headers[logical]=logicalBody.slice(0,logicalBody.indexOf("\n")+1);
const original=pinned(bodyMap[target],lock.original_target,"original complete I64 body"),aliasBody=original.replace("fn "+target+"(","fn "+alias+"(");
pinned(aliasBody,lock.alias,"original declaration-only I64 alias");need(aliasBody.replace("fn "+alias+"(","fn "+target+"(")===original,"complete I64 inverse");
bodyMap[target]=wrapper;bodyMap[alias]=aliasBody;headers[target]=wrapper.slice(0,wrapper.indexOf("\n")+1);headers[alias]=aliasBody.slice(0,aliasBody.indexOf("\n")+1);
const oldOrder=previous.whole_original_topological_function_order,newOrder=[...oldOrder],where=newOrder.indexOf(target);need(where>=0&&!newOrder.includes(alias),"new alias vacant");newOrder.splice(where,0,alias);
const positions=Object.fromEntries(newOrder.map((n,i)=>[n,i]));
const groups=previous.dependency_constrained_regrouping.complete_groups.map(x=>[...x]);
need(groups[31].includes(moved)&&groups[31].length===65&&groups[30].length===34,"fixed minimal original group boundary");
need(!(bodyMap[moved].match(/ = call\(/g)||[]).length,"moved entire table helper has no callees");
groups[31].splice(groups[31].indexOf(moved),1);groups[30].push(moved);groups[31].push(alias);
groups[30].sort((a,b)=>positions[a]-positions[b]);groups[31].sort((a,b)=>positions[a]-positions[b]);
const assigned={};groups.forEach((g,i)=>g.forEach(n=>{need(!Object.hasOwn(assigned,n),"complete unique3435 assignment");assigned[n]=i;}));
need(Object.keys(assigned).length===3435&&groups.length===60&&groups[30].length===35&&groups[31].length===65,"original60 core units and65 function threshold");
const units={};const roster=previous.unit_roster.map(x=>JSON.parse(JSON.stringify(x)));
for(const i of[30,31]){
 const names=groups[i],calls=new Set(names.flatMap(n=>[...bodyMap[n].matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g)].map(m=>m[1])));
 const declarations=[...calls].filter(n=>!names.includes(n)).sort().map(n=>{need(typeof headers[n]==="string","full original callee header "+n);return headers[n].replace(/ entry\(\w+\)\n$/," external()\n");});
 const name=roster[i+1].name,raw="hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+names.join(",")+")\n"+declarations.join("")+names.map(n=>bodyMap[n]).join("");
 const p=parse(raw);need(names.length<=65&&p.instructions<=3600&&p.blocks<=1000,"unchanged original group thresholds");
 for(const[n,b]of Object.entries(p.defs))need(b===bodyMap[n],"every emitted whole function exact "+n);
 units[i]=raw;roster[i+1]=fact(name,raw,p);
}
function calls(p){let all=0,external=0;for(const b of Object.values(p.defs)){const c=[...b.matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g)].map(m=>m[1]);all+=c.length;external+=c.filter(n=>!Object.hasOwn(p.defs,n)).length;}return{all,external};}
const oldCounts=[calls(originals[30].parsed),calls(originals[31].parsed)],newCounts=[calls(parse(units[30])),calls(parse(units[31]))];
const allCalls=previous.dependency_constrained_regrouping.complete_call_sites+newCounts.reduce((a,x)=>a+x.all,0)-oldCounts.reduce((a,x)=>a+x.all,0);
const externalCalls=previous.dependency_constrained_regrouping.predicted_external_call_sites+newCounts.reduce((a,x)=>a+x.external,0)-oldCounts.reduce((a,x)=>a+x.external,0);
need(externalCalls<32768,"unchanged original linker external-call prediction bound");
const providers={};for(const r of roster)for(const n of r.exports){need(!Object.hasOwn(providers,n),"unique entire export provider");providers[n]=r.name;}
const deps={};for(const r of roster){const d=new Set();for(const n of Object.keys(r.imports)){need(providers[n]&&providers[n]!==r.name,"complete actual provider "+n);d.add(providers[n]);}deps[r.name]=[...d].sort();}
const layers=[],done=new Set();while(done.size<roster.length){const ready=roster.map(x=>x.name).filter(n=>!done.has(n)&&deps[n].every(x=>done.has(x))).sort();need(ready.length>0,"whole62 module DAG");layers.push(ready);ready.forEach(x=>done.add(x));}
for(const r of roster.filter(x=>x.name!=="rng03"&&x.name!=="owners")){const group=assigned[r.complete_defined_function_order[0]];need(r.complete_defined_function_order.every(n=>Object.hasOwn(assigned,n)&&assigned[n]===group&&roster[group+1].name===r.name),"all complete fixed group members: "+r.name);need(Object.keys(r.imports).every(c=>!Object.hasOwn(assigned,c)||assigned[c]<=group),"all module imports point to earlier or same group: "+r.name);}
const wrapperBlocks=(wrapper.match(/^block /gm)||[]).length,wrapperInstructions=(wrapper.match(/ = /g)||[]).length;
const manifest=JSON.parse(JSON.stringify(previous.manifest));manifest.name="bool-not3435-v1";manifest.runtime={path:"runtime.hepta",sha256:lock.source.sha256,functions:3435,blocks:previous.manifest.runtime.blocks+wrapperBlocks,instructions:previous.manifest.runtime.instructions+wrapperInstructions};
manifest.units=roster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}));
const manifestRaw=pretty(manifest);
const plan={schema:"heptatorch.bool3435.complete-call-affinity-partition.v1",status:"SOURCE_PLAN_NATIVE_PENDING",source:lock.source,prefix:previous.prefix,manifest,manifest_raw:manifestRaw,manifest_identity:identity(manifestRaw),unit_roster:roster,complete_function_count:3435,total_native_defined_functions:roster.reduce((a,r)=>a+r.functions,0),global_exports:Object.keys(providers).length,complete_import_declarations_checked:roster.reduce((a,r)=>a+Object.keys(r.imports).length,0),module_dependencies:deps,module_dependency_layers:layers,units_planned:62,all_core_bodies_matched:true,all_original_core_function_ABIs_preserved:true,whole_original_support_units_unchanged:true,support_helpers_appended_to_core:false,whole_original_topological_function_order:newOrder,dependency_constrained_regrouping:{complete_groups:groups,assignment:assigned,unchanged_group_thresholds:previous.dependency_constrained_regrouping.unchanged_group_thresholds,maximum_core_functions:Math.max(...roster.slice(1,-1).map(r=>r.functions)),maximum_core_instructions:Math.max(...roster.slice(1,-1).map(r=>r.instructions)),maximum_core_blocks:Math.max(...roster.slice(1,-1).map(r=>r.blocks)),maximum_unit_signatures:Math.max(...roster.map(r=>r.signatures)),maximum_source_bytes:Math.max(...roster.map(r=>r.source.bytes)),complete_call_sites:allCalls,predicted_external_call_sites:externalCalls,source_prediction_margin_to32768:32768-externalCalls},unchanged_original_builder_limits:limits,original_parser_builder:identity(builder),parent_partitioner:identity(originalPartition),parent_plan:identity(parentPlanRaw),complete_small_change:{wrapper:lock.wrapper,alias:lock.alias,moved_whole_unchanged_function:{name:moved,source:identity(bodyMap[moved]),from:31,to:30,callee_count:0},changed_unit_indices:[30,31],unchanged_complete_unit_sources:60,all_other_group_memberships_and_order_unchanged:true,old_runtime_module_names_preserved_as_names_only:true},Python_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
need(plan.total_native_defined_functions===3463&&plan.global_exports===3446,"all3435 plus original support populations");
for(let i=0;i<60;i++)if(i!==30&&i!==31)need(eq(groups[i],previous.dependency_constrained_regrouping.complete_groups[i])&&eq(roster[i+1],previous.unit_roster[i+1]),"complete unchanged group and unit "+i);
const planRaw=pretty(plan),edits=[];let partition=originalPartition;
function edit(before,after){need(before!==after&&partition.split(before).length===2,"unique complete partition edit");const at=partition.indexOf(before),prior=partition;partition=partition.replace(before,after);edits.push({before,after,at,before_source:identity(prior),after_source:identity(partition)});}
edit('len(PLAN_RAW) == 1168267 and build.sha(PLAN_RAW) == "c270a91af37ea8402378b561757e1c2d1c73de05e1f4a84c9cfdefe075e4d426"','len(PLAN_RAW) == '+planRaw.length+' and build.sha(PLAN_RAW) == "'+identity(planRaw).sha256+'"');
edit('"whole frozen complete3434 affinity plan"','"whole frozen complete3435 Bool affinity plan"');
edit('"heptatorch.legacy3434.complete-call-affinity-partition.v1"','"heptatorch.bool3435.complete-call-affinity-partition.v1"');
edit('PLAN["source"] == {"bytes":11274792,"sha256":"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}','PLAN["source"] == '+JSON.stringify(lock.source));
edit('PLAN["complete_function_count"] == 3434','PLAN["complete_function_count"] == 3435');
edit('PLAN["total_native_defined_functions"] == 3462','PLAN["total_native_defined_functions"] == 3463');
edit('len(assigned) == 3434','len(assigned) == 3435');
edit('total_definitions == 3462 and total_calls == 38626\n                  and external_calls == 32057 and external_calls < 32768','total_definitions == 3463 and total_calls == '+allCalls+'\n                  and external_calls == '+externalCalls+' and external_calls < 32768');
let gi=partition,ci=partition;for(const e of [...edits].reverse()){need(gi.split(e.after).length===2&&ci.slice(e.at,e.at+e.after.length)===e.after,"both inverse contexts");gi=gi.replace(e.after,e.before);ci=ci.slice(0,e.at)+e.before+ci.slice(e.at+e.after.length);}need(gi===ci&&gi===originalPartition,"whole original partitioner both inverses");
return{plan,complete_plan:planRaw,complete_partitioner:partition,complete_original_builder:builder,complete_two_changed_units:units,complete_partition_derivation:{original:identity(originalPartition),current:identity(partition),edits,whole_global_inverse:true,whole_coordinate_inverse:true},report:{schema:"heptatorch.bool3435.affinity62.source-plan-review.v1",status:"PASS_EXACT_SMALL_SOURCE_PLAN_DERIVATION_ONLY",source:lock.source,parent:lock.parent,plan:identity(planRaw),partitioner:identity(partition),builder:identity(builder),all_calls:allCalls,predicted_external_calls:externalCalls,changed_units:[30,31].map(i=>roster[i+1]),unchanged_units:60,limits,fullsource_not_loaded_by_this_small_reviewer:true,original_whole3434_plan_and_three_dependency_bodies_bound:true,all_changed_emitted_bodies_exact:true,original_runtime_budget_unchanged:true,Python_executed:false,native_executed:false,Torch_executed:false,checks,check_count}};
}