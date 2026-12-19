function buildBoolOrdinary57Plan(combined,boolParent,input,identity){
"use strict";
let checkCount=0;const checks=[];
const need=(v,m)=>{if(!v)throw Error("Bool+ordinary57 plan: "+m);checkCount++;if(checks.length<500)checks.push(m);};
const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),pretty=v=>JSON.stringify(canonical(v),null,2)+"\n";
const pin=(raw,p,label)=>{need(typeof raw==="string"&&eq(identity(raw),p),"complete source pin: "+label);return raw;};
const oldPlan=JSON.parse(pin(input.complete_original_plan,{bytes:1688059,sha256:"847787c6d4fdc899b54cb17b94c844d9af89401b945fb5b7704aa74a00d798bc"},"Bool3435 frozen62"));
pin(boolParent,oldPlan.source,"complete Bool3435 parent");
pin(combined,{bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"},"complete combined3435");
pin(input.complete_original_partitioner,{bytes:11504,sha256:"6e937de9037e0e972244007ff6e20f114fdab16d01d31b727566bd0f0105fc31"},"original Bool partitioner");
pin(input.complete_original_builder,{bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},"unchanged original parser/builder");
pin(input.complete_rng,{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},"whole original independent rng03");
pin(input.complete_owners,{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},"whole original independent Owner");
const limits=oldPlan.unchanged_original_builder_limits,NAME="[A-Za-z_][A-Za-z_0-9]*";
const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
function parse(raw,unit=false){
 need(typeof raw==="string"&&!/[^\x00-\x7f]/.test(raw),"complete ASCII source");
 const first=new RegExp("^hia-asm.v1 hepta.hia.program.v8 "+NAME+"\\n").exec(raw);need(first!==null,"original source header");
 let cursor=first[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"whole exports line");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+NAME+"$").test(x)),"unique valid exports");cursor=end+2;}
 need(Boolean(exports.length)===unit,"exact original aggregate/unit envelope");
 const definitions={},imports={},signatures={},calls={};
 while(cursor<raw.length){HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m!==null,"whole declaration at "+cursor);const n=m[1];need(!Object.hasOwn(signatures,n),"unique declaration "+n);
 const parameters=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(parameters.every(p=>new RegExp("^"+NAME+":"+NAME+"$").test(p))&&parameters.length<=limits.parameters&&results.length<=limits.results&&new Set(effects).size===effects.length,"original parameter/result/effect bounds "+n);
 signatures[n]=[parameters.map(p=>p.split(":")[1]),results,[...effects].sort()];
 if(m[5]==="external()"){imports[n]=signatures[n];cursor=HEADER.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"complete body "+n);const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(new RegExp("^block "+NAME+"\\(([^\\n]*)\\)$","gm"))];
 need(blocks.length>0&&blocks.length<=limits.blocks_per_function&&blocks.every(b=>!b[1]||b[1].split(",").length<=limits.parameters),"all original block bounds "+n);
 const targets=[...body.matchAll(new RegExp('\\{"function"\\s*:\\s*"('+NAME+')"\\}',"g"))].map(x=>x[1]);need(targets.length===body.split(" = call(").length-1,"every call consumed "+n);definitions[n]=body;calls[n]=[...new Set(targets)];cursor=end+5;
 }
 need(cursor===raw.length&&Object.keys(definitions).length>0&&exports.every(n=>Object.hasOwn(definitions,n)),"whole EOF and local exports");
 const result={definitions,imports,signatures,exports,calls,functions:Object.keys(definitions).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1};
 if(!unit)need(Object.keys(imports).length===0,"aggregate has no imports");
 else {for(const[k,v]of Object.entries({source_bytes:raw.length,functions:Object.keys(signatures).length,blocks:result.blocks,instructions:result.instructions}))need(v<=limits[k],"original unit "+k+" hard limit");for(const[n,targets]of Object.entries(calls))need(targets.every(c=>Object.hasOwn(signatures,c)),"all callees declared "+n);}
 return result;
}
const old=parse(boolParent),current=parse(combined),rng=parse(input.complete_rng,true),owners=parse(input.complete_owners,true);
need(eq(Object.keys(current.definitions),Object.keys(old.definitions))&&current.functions===3435,"all3435 same aggregate order");
need(eq(Object.keys(old.definitions).filter(n=>old.definitions[n]!==current.definitions[n]),["backward_command"]),"only approved ordinary57 body differs");
need(old.definitions.backward_command.replace('{"function":"ranknf32dag_extended"}','{"function":"ranknf32dag_graph"}')===current.definitions.backward_command,"exact original call-target change");
for(const n of Object.keys(old.definitions))need(eq(old.signatures[n],current.signatures[n]),"complete preserved ABI "+n);
const external=new Set(rng.exports);
function topology(parsed){const ordered=[],done=new Set(),active=new Set();function visit(n){if(external.has(n))return;need(Object.hasOwn(parsed.definitions,n)&&!active.has(n),"known acyclic original DFS "+n);if(done.has(n))return;active.add(n);for(const c of [...parsed.calls[n]].sort())visit(c);active.delete(n);done.add(n);ordered.push(n);}for(const n of Object.keys(parsed.definitions))visit(n);need(ordered.length===3435,"whole DFS covers every core");return ordered;}
const oldOrder=topology(old),newOrder=topology(current);need(eq(oldOrder,oldPlan.whole_original_topological_function_order),"complete original Bool DFS reproduced");
const oldGroups=oldPlan.dependency_constrained_regrouping.complete_groups,positions=Object.fromEntries(newOrder.map((n,i)=>[n,i]));
const groups=oldGroups.map(g=>[...g].sort((a,b)=>positions[a]-positions[b])),assigned={};
need(groups.length===60,"original60 core groups");groups.forEach((g,i)=>{need(g.length>0&&g.length<=65&&new Set(g).size===g.length&&eq([...g].sort(),[...oldGroups[i]].sort()),"whole unchanged membership and original count group"+i);for(const n of g){need(!Object.hasOwn(assigned,n),"unique complete group ownership "+n);assigned[n]=i;}const ni=g.reduce((a,n)=>a+current.definitions[n].split(" = ").length-1,0),nb=g.reduce((a,n)=>a+(current.definitions[n].match(/^block /gm)||[]).length,0),called=new Set(g.flatMap(n=>current.calls[n]));need(ni<=3600&&nb<=1000&&new Set([...g,...called]).size<=limits.functions,"all original frozen group thresholds "+i);});
need(Object.keys(assigned).length===3435&&eq(assigned,oldPlan.dependency_constrained_regrouping.assignment),"all unchanged complete assignment");
for(const[n,i]of Object.entries(assigned))for(const c of current.calls[n])need(external.has(c)||assigned[c]<=i,"original module dependency order "+n+" -> "+c);
function emit(parsed,g,name){const local=new Set(g),calls=new Set(g.flatMap(n=>parsed.calls[n])),declarations=[...calls].filter(n=>!local.has(n)).sort().map(n=>{const body=external.has(n)?rng.definitions[n]:parsed.definitions[n];need(typeof body==="string","full independent or core callee "+n);return body.slice(0,body.indexOf("\n")).replace(/ entry\(\w+\)$/," external()")+"\n";});return "hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+g.join(",")+")\n"+declarations.join("")+g.map(n=>parsed.definitions[n]).join("");}
function fact(name,raw,p){return{name,path:"units/"+name+".hepta",source:identity(raw),functions:p.functions,signatures:Object.keys(p.signatures).length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:p.imports,complete_defined_function_order:Object.keys(p.definitions)};}
const unitRoster=[],changedUnits={},unitChecks=[],providers={},unitParsed=[];let allCalls=0,externalCalls=0,totalDefinitions=0;
for(let ordinal=0;ordinal<62;ordinal++){const wanted=oldPlan.unit_roster[ordinal],support=ordinal===0?input.complete_rng:ordinal===61?input.complete_owners:null;
 const oldRaw=support??emit(old,oldGroups[ordinal-1],wanted.name),oldParsed=parse(oldRaw,true);
 need(eq(fact(wanted.name,oldRaw,oldParsed),wanted),"entire old unit reproduced "+wanted.name);
 const raw=support??emit(current,groups[ordinal-1],wanted.name),p=parse(raw,true),row=fact(wanted.name,raw,p);
 if(!support){need(eq([...p.exports].sort(),Object.keys(p.definitions).sort()),"all core definitions exported "+wanted.name);for(const[n,b]of Object.entries(p.definitions))need(b===current.definitions[n],"whole core body reproduced "+n);}
 for(const n of p.exports){need(!Object.hasOwn(providers,n),"unique whole module-qualified export "+n);providers[n]={unit:wanted.name,signature:p.signatures[n]};}
 for(const body of Object.values(p.definitions)){const targets=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);allCalls+=targets.length;externalCalls+=targets.filter(n=>!Object.hasOwn(p.definitions,n)).length;}
 totalDefinitions+=p.functions;unitRoster.push(row);unitParsed.push(p);
 const changed=raw!==oldRaw;if(changed)changedUnits[wanted.name]={ordinal,complete_original:oldRaw,complete_current:raw,original:wanted,current:row};
 unitChecks.push({ordinal,name:wanted.name,original_source:wanted.source,current_source:row.source,whole_bytes_unchanged:!changed,all_original_definitions_ABI_preserved:Object.keys(oldParsed.definitions).every(n=>eq(oldParsed.signatures[n],p.signatures[n])),old_defined_order:Object.keys(oldParsed.definitions),current_defined_order:Object.keys(p.definitions),all_current_bodies_exact:true});
}
need(totalDefinitions===3463&&Object.keys(providers).length===3446&&unitRoster.length===62,"original full support/core/export census");
need(allCalls===38629&&externalCalls===32060&&externalCalls<32768,"unchanged bounded source call prediction, not actual ELF");
const dependencies={};for(let i=0;i<unitRoster.length;i++){const row=unitRoster[i],p=unitParsed[i],d=new Set();for(const[n,sig]of Object.entries(p.imports)){need(Object.hasOwn(providers,n)&&providers[n].unit!==row.name&&eq(providers[n].signature,sig),"entire imported ABI and provider "+row.name+" -> "+n);d.add(providers[n].unit);}dependencies[row.name]=[...d].sort();}
const done=new Set(),layers=[];while(done.size<62){const ready=unitRoster.map(x=>x.name).filter(n=>!done.has(n)&&dependencies[n].every(d=>done.has(d))).sort();need(ready.length>0,"whole62 module DAG");layers.push(ready);ready.forEach(n=>done.add(n));}
const manifest={...oldPlan.manifest,name:"bool-ordinary57-3435-v1",runtime:{...oldPlan.manifest.runtime,sha256:identity(combined).sha256,functions:current.functions,blocks:current.blocks,instructions:current.instructions},units:unitRoster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))};
const manifestRaw=pretty(manifest),plan=JSON.parse(input.complete_original_plan);
plan.schema="heptatorch.bool-ordinary57.complete-call-affinity-partition.v1";plan.status="SOURCE_PLAN_NATIVE_PENDING";plan.source=identity(combined);plan.manifest=manifest;plan.manifest_raw=manifestRaw;plan.manifest_identity=identity(manifestRaw);plan.unit_roster=unitRoster;plan.module_dependencies=dependencies;plan.module_dependency_layers=layers;plan.whole_original_topological_function_order=newOrder;plan.complete_import_declarations_checked=unitRoster.reduce((a,r)=>a+Object.keys(r.imports).length,0);
plan.dependency_constrained_regrouping.complete_groups=groups;plan.dependency_constrained_regrouping.assignment=assigned;plan.dependency_constrained_regrouping.maximum_core_functions=Math.max(...unitRoster.slice(1,-1).map(r=>r.functions));plan.dependency_constrained_regrouping.maximum_core_instructions=Math.max(...unitRoster.slice(1,-1).map(r=>r.instructions));plan.dependency_constrained_regrouping.maximum_core_blocks=Math.max(...unitRoster.slice(1,-1).map(r=>r.blocks));plan.dependency_constrained_regrouping.maximum_unit_signatures=Math.max(...unitRoster.map(r=>r.signatures));plan.dependency_constrained_regrouping.maximum_source_bytes=Math.max(...unitRoster.map(r=>r.source.bytes));
plan.parent_plan=identity(input.complete_original_plan);plan.parent_partitioner=identity(input.complete_original_partitioner);plan.complete_small_change={approved_function:"backward_command",original:identity(old.definitions.backward_command),current:identity(current.definitions.backward_command),whole_function_call_target_change_only:true,all3434_other_Bool_functions_unchanged:true,all_memberships_unchanged:true,order_changed_group_indices:groups.flatMap((g,i)=>eq(g,oldGroups[i])?[]:[i]),changed_unit_names:Object.keys(changedUnits),unchanged_complete_unit_sources:62-Object.keys(changedUnits).length,old_runtime_module_names_preserved_as_names_only:true};
plan.original_Bool_source_delta=oldPlan.complete_small_change;plan.original_Bool_parent_plan=oldPlan.parent_plan;plan.original_Bool_partitioner=identity(input.complete_original_partitioner);plan.actual_ELF_relocation_rows_received=false;
const planRaw=pretty(plan),edits=[];let partition=input.complete_original_partitioner;
function replace(before,after){need(before!==after&&partition.split(before).length===2,"whole unique partition edit");const at=partition.indexOf(before),prior=partition;partition=partition.replace(before,after);edits.push({at,before,after,before_source:identity(prior),after_source:identity(partition)});}
replace('len(PLAN_RAW) == 1688059 and build.sha(PLAN_RAW) == "847787c6d4fdc899b54cb17b94c844d9af89401b945fb5b7704aa74a00d798bc"','len(PLAN_RAW) == '+planRaw.length+' and build.sha(PLAN_RAW) == "'+identity(planRaw).sha256+'"');
replace('"whole frozen complete3435 Bool affinity plan"','"whole frozen complete3435 Bool and ordinary57 affinity plan"');
replace('"heptatorch.bool3435.complete-call-affinity-partition.v1"','"heptatorch.bool-ordinary57.complete-call-affinity-partition.v1"');
replace('PLAN["source"] == {"bytes":11275915,"sha256":"b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"}','PLAN["source"] == '+JSON.stringify(identity(combined)));
let gi=partition,ci=partition;for(const e of edits.slice().reverse()){need(gi.split(e.after).length===2&&ci.slice(e.at,e.at+e.after.length)===e.after,"complete partition inverse contexts");gi=gi.replace(e.after,e.before);ci=ci.slice(0,e.at)+e.before+ci.slice(e.at+e.after.length);}need(gi===ci&&gi===input.complete_original_partitioner,"complete partitioner global and positional inverses");
const report={schema:"heptatorch.bool-ordinary57.affinity62.source-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_EMISSION_AND_REPARSE_ONLY",source:identity(combined),bool_parent:identity(boolParent),plan:identity(planRaw),partitioner:identity(partition),original_builder:identity(input.complete_original_builder),original_limits:limits,all62_original_units_reproduced:true,all62_current_units_emitted_and_reparsed:true,all3435_current_function_bodies_bound:true,all3435_original_ABIs_preserved:true,whole_support_bytes_unchanged:true,all_original_group_memberships_unchanged:true,changed_units:Object.values(changedUnits).map(x=>({ordinal:x.ordinal,name:x.current.name,original:x.original.source,current:x.current.source,old_signatures:x.original.signatures,current_signatures:x.current.signatures})),unit_checks:unitChecks,source_call_sites:allCalls,predicted_external_source_call_sites:externalCalls,unchanged32768_prediction_margin:32768-externalCalls,complete_import_declarations_checked:plan.complete_import_declarations_checked,module_dependencies:dependencies,module_dependency_layers:layers,source_prediction_is_not_actual_ELF:true,check_count:checkCount,first_complete_check_labels:checks,Python_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,all22_qualified:false,retained3438_combined:false,qualification:"HOLD"};
return {plan,complete_plan:planRaw,complete_partitioner:partition,complete_original_builder:input.complete_original_builder,complete_changed_units:changedUnits,partition_derivation:{original:identity(input.complete_original_partitioner),current:identity(partition),edits,whole_global_inverse:true,whole_coordinate_inverse:true},report};
}