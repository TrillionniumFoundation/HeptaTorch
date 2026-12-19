function buildSaved6Prefix3445Partition(parent,input,identity){
"use strict";
let count=0;const firstChecks=[],need=(ok,label)=>{if(!ok)throw Error("saved6-prefix3445 partition: "+label);count++;if(firstChecks.length<500)firstChecks.push(label);};
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),pretty=x=>JSON.stringify(canonical(x),null,2)+"\n";
const pin=(raw,p,label)=>{need(typeof raw==="string"&&eq(identity(raw),p),"complete fixed bytes: "+label);return raw;};
const oldPlan=JSON.parse(pin(input.complete_original_plan,{bytes:1694631,sha256:"8711ecd2653b7ed9139564827ff1ea53639414f006ec8a9038b0a65addcd576b"},"original complete Int643439 plan"));
pin(input.complete_original_plan_program,{bytes:21748,sha256:"87c45b33a37da89f3fa58a5d212702d4512e2d6a592fbedef4af4a1b55d61b00"},"original exact planner");
pin(input.complete_original_partitioner,{bytes:11561,sha256:"8ac831e408677cd9b1869bb04662e44727b58383661865990727f050dcda2978"},"original complete portable partitioner");
pin(input.complete_original_builder,{bytes:18770,sha256:"06bb7b0bda41dae02b7160ec22f933914f45fb64bf1b487e4a7cfe7fec8acd60"},"original complete portable builder");
pin(input.complete_original_replay,{bytes:2526,sha256:"705bf0b6c12302b5f67645d1d3eec32cb2decdf6bf6ace166b65327f845ac250"},"original historical replay preserved");
pin(input.complete_rng,{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},"unchanged rng03");
const draft=JSON.parse(pin(input.complete_draft,{bytes:218380,sha256:"bd4ddb6febe3cc0f4f094762882eaffa5b84e70ff953c5b3b01161c698051270"},"complete six-helper and Owner draft"));
const parentIndex=JSON.parse(pin(input.complete_parent_index,{bytes:2731,sha256:"5b879911ccb43e4e1e310124be1e9bff1dd662b8cd3901da58bfd01cee1716c7"},"complete four-part parent index"));
const parentPin={bytes:11299969,sha256:"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"};
pin(parent,parentPin,"entire fixed3439 aggregate");need(eq(parentPin,oldPlan.source)&&eq(parentPin,parentIndex.source),"parent agrees with plan and four-part index");
let off=0;for(const [ordinal,row] of parentIndex.parts.entries()){need(row.part===ordinal&&row.offset===off,"complete parent part order and offset "+ordinal);pin(parent.slice(off,off+row.bytes),{bytes:row.bytes,sha256:row.sha256},"entire original part "+ordinal);off+=row.bytes;}
need(off===parent.length&&parentIndex.parts.length===4,"complete parent coverage");
const helpers=pin(draft.complete_fragment,{bytes:42797,sha256:"058a6abb3f30adc148bb9e8127506a840be24b2697aa7859eef1cb6f4a917777"},"six complete appended helpers");
const oldOwner=pin(draft.complete_original_inputs.original_Owner,{bytes:23247,sha256:"4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"},"original full Owner");
const newOwner=pin(draft.complete_candidate_Owner,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"new full Owner");
const combined=parent+helpers,candidatePin={bytes:11342766,sha256:"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"};
pin(combined,candidatePin,"root-composed exact3445 aggregate");
need(combined.slice(0,parent.length)===parent&&combined.slice(parent.length)===helpers,"whole source exact append and inverse");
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

const parserStart=input.complete_original_plan_program.indexOf("const limits=oldPlan.unchanged_original_builder_limits"),parserEnd=input.complete_original_plan_program.indexOf("\nconst old=parse(parent)",parserStart);
need(parserStart===3018&&parserEnd===6017,"original complete parser interval");
const originalParser=input.complete_original_plan_program.slice(parserStart,parserEnd);
need(originalParser.includes(parse.toString())&&originalParser.split(parse.toString()).length===2,"entire original parse function reused");
const old=parse(parent),current=parse(combined),rng=parse(input.complete_rng,true),oldOwnerParsed=parse(oldOwner,true),newOwnerParsed=parse(newOwner,true);
const helperNames=Object.keys(draft.complete_helpers),oldNames=Object.keys(old.definitions),currentNames=Object.keys(current.definitions);
need(helperNames.length===6&&helperNames.join(",")==="saved6prefix_v1_request,saved6prefix_v1_probe,saved6prefix_v1_select,saved6prefix_v1_run,saved6prefix_v1_execute,saved6prefix_v1_prepare","six fixed helper names/order");
need(old.functions===3439&&current.functions===3445&&eq(currentNames,oldNames.concat(helperNames)),"all old definitions and exact six append order");
for(const n of oldNames){need(old.definitions[n]===current.definitions[n],"whole original core body "+n);need(eq(old.signatures[n],current.signatures[n]),"whole original ABI/effects "+n);}
for(const n of helperNames)need(current.definitions[n]===draft.complete_helpers[n],"entire appended helper "+n);
need(helperNames.map(n=>current.definitions[n]).join("")===helpers,"complete helper fragment without omitted bytes");
for(const [n,b] of Object.entries(draft.complete_original_inputs.original_retained_helpers))need(old.definitions[n]===b,"unchanged four error7 helper "+n);
for(const [n,b] of Object.entries(draft.complete_original_inputs.original_F32_functions))need(old.definitions[n]===b,"fixed original F32 body "+n);
function derivation(original,edits,label){
 let raw=original;const rows=[];
 for(const e of edits){need(e.before!==e.after&&raw.split(e.before).length===2,label+" unique forward text "+e.label);const at=raw.indexOf(e.before),before=raw;raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);rows.push({label:e.label,offset:at,before:e.before,after:e.after,whole_before:identity(before),whole_after:identity(raw)});if(e.offset!==undefined)need(e.offset===at&&eq(e.whole_before,identity(before))&&eq(e.whole_after,identity(raw)),label+" entire original ledger stage "+e.label);}
 let global=raw,coordinate=raw;
 for(const e of rows.slice().reverse()){need(global.split(e.after).length===2&&coordinate.slice(e.offset,e.offset+e.after.length)===e.after,label+" inverse intervals "+e.label);global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.offset)+e.before+coordinate.slice(e.offset+e.after.length);need(global===coordinate&&eq(identity(global),e.whole_before),label+" complete inverse source "+e.label);}
 need(global===original&&coordinate===original,label+" two exact full inverses");
 return{original:identity(original),current:identity(raw),edits:rows,whole_global_inverse:true,whole_coordinate_inverse:true,complete_current:raw};
}
const OwnerDerivation=derivation(oldOwner,draft.complete_source_ledgers.slice(-3),"Owner");
need(OwnerDerivation.complete_current===newOwner,"complete frozen Owner three-edit derivation");
need(eq(Object.keys(oldOwnerParsed.definitions),Object.keys(newOwnerParsed.definitions))&&newOwnerParsed.functions===10,"all ten original Owner definition names and order");
for(const n of Object.keys(oldOwnerParsed.definitions)){need(eq(oldOwnerParsed.signatures[n],newOwnerParsed.signatures[n]),"all Owner defined ABI/effects "+n);if(n!=="step_impl")need(oldOwnerParsed.definitions[n]===newOwnerParsed.definitions[n],"entire other Owner definition "+n);}
need(eq(Object.keys(newOwnerParsed.imports).sort(),Object.keys(oldOwnerParsed.imports).concat("saved6prefix_v1_prepare").sort()),"only one added Owner import");
for(const n of Object.keys(oldOwnerParsed.imports))need(eq(oldOwnerParsed.imports[n],newOwnerParsed.imports[n]),"whole retained Owner import ABI "+n);
const external=new Set(rng.exports);
function topology(parsed){
 const ordered=[],done=new Set(),active=new Set();
 function visit(n){if(external.has(n))return;need(Object.hasOwn(parsed.definitions,n)&&!active.has(n),"known acyclic original DFS "+n);if(done.has(n))return;active.add(n);for(const c of [...parsed.calls[n]].sort())visit(c);active.delete(n);done.add(n);ordered.push(n);}
 for(const n of Object.keys(parsed.definitions))visit(n);
 need(ordered.length===parsed.functions,"whole DFS population");return ordered;
}
const oldOrder=topology(old),newOrder=topology(current),oldGroups=oldPlan.dependency_constrained_regrouping.complete_groups;
need(eq(oldOrder,oldPlan.whole_original_topological_function_order)&&eq(newOrder.slice(0,oldOrder.length),oldOrder),"entire original DFS and prefix reproduced");
const addedOrder=newOrder.filter(n=>helperNames.includes(n)),groups=oldGroups.map(g=>g.slice()).concat([addedOrder]),assigned={},positions=Object.fromEntries(newOrder.map((n,i)=>[n,i]));
need(oldGroups.length===60&&groups.length===61&&addedOrder.length===6,"sixty frozen groups plus one six-helper group");
groups.forEach((g,i)=>{
 need(g.length>0&&g.length<=65&&new Set(g).size===g.length&&eq(g,[...g].sort((a,b)=>positions[a]-positions[b])),"complete ordered group "+i);
 if(i<60)need(eq(g,oldGroups[i]),"exact original group membership/order "+i);
 for(const n of g){need(Object.hasOwn(current.definitions,n)&&!Object.hasOwn(assigned,n),"single complete group owner "+n);assigned[n]=i;}
 const ni=g.reduce((s,n)=>s+current.definitions[n].split(" = ").length-1,0),nb=g.reduce((s,n)=>s+(current.definitions[n].match(/^block /gm)||[]).length,0),called=new Set(g.flatMap(n=>current.calls[n]));
 need(ni<=3600&&nb<=1000&&new Set([...g,...called]).size<=limits.functions,"all original packing thresholds "+i);
});
need(Object.keys(assigned).length===3445&&eq(Object.fromEntries(oldNames.map(n=>[n,assigned[n]])),oldPlan.dependency_constrained_regrouping.assignment),"old complete assignment and full new coverage");
for(const[n,i]of Object.entries(assigned))for(const c of current.calls[n])need(external.has(c)||assigned[c]<=i,"module dependency precedes caller "+n+" -> "+c);
need(groups.length+2<=limits.objects,"original64 object limit");
function emit(parsed,g,name){
 const local=new Set(g),calls=new Set(g.flatMap(n=>parsed.calls[n]));
 const declarations=[...calls].filter(n=>!local.has(n)).sort().map(n=>{const body=external.has(n)?rng.definitions[n]:parsed.definitions[n];need(typeof body==="string","whole original/core import provider "+n);return body.slice(0,body.indexOf("\n")).replace(/ entry\(\w+\)$/," external()")+"\n";});
 return "hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+g.join(",")+")\n"+declarations.join("")+g.map(n=>parsed.definitions[n]).join("");
}
function fact(name,raw,q){return{name,path:"units/"+name+".hepta",source:identity(raw),functions:q.functions,signatures:Object.keys(q.signatures).length,blocks:q.blocks,instructions:q.instructions,exports:q.exports,imports:q.imports,complete_defined_function_order:Object.keys(q.definitions)};}
function calls(q){
 let all=0,outside=0;const functions=[];
 for(const[n,body]of Object.entries(q.definitions)){const targets=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);need(targets.length===body.split(" = call(").length-1,"all local call sites consumed "+n);const ext=targets.filter(c=>!Object.hasOwn(q.definitions,c));all+=targets.length;outside+=ext.length;functions.push({name:n,all_calls:targets.length,external_calls:ext.length});}
 return{all_calls:all,external_calls:outside,functions};
}
const prefix=oldPlan.prefix;need(prefix==="legacy202_3434_v1","original unit names retained only as module identifiers");
const oldRows=[],unitRoster=[],unitChecks=[],newUnitSources={},providers={},parsedUnits=[],unitCalls=[];
let oldCalls=0,oldExternal=0,allCalls=0,externalCalls=0,totalDefinitions=0;
for(let ordinal=0;ordinal<62;ordinal++){
 const wanted=oldPlan.unit_roster[ordinal],raw=ordinal===0?input.complete_rng:ordinal===61?oldOwner:emit(old,oldGroups[ordinal-1],wanted.name);
 const q=parse(raw,true),row=fact(wanted.name,raw,q),cs=calls(q);
 need(eq(row,wanted),"complete original62 unit identity/ABI/order/cost "+wanted.name);
 oldRows.push(row);oldCalls+=cs.all_calls;oldExternal+=cs.external_calls;
}
need(oldCalls===38701&&oldExternal===32129&&oldCalls===oldPlan.dependency_constrained_regrouping.complete_call_sites&&oldExternal===oldPlan.dependency_constrained_regrouping.predicted_external_call_sites,"complete original source-call census");
for(let ordinal=0;ordinal<63;ordinal++){
 const name=ordinal===0?"rng03":ordinal===62?"owners":prefix+"_"+String(ordinal-1).padStart(2,"0");
 const raw=ordinal===0?input.complete_rng:ordinal===62?newOwner:emit(current,groups[ordinal-1],name);
 const q=parse(raw,true),row=fact(name,raw,q),cs=calls(q);
 if(ordinal<=60)need(eq(row,oldRows[ordinal]),"old60 core and rng whole unit bytes/ABI/cost unchanged "+name);
 if(ordinal>0&&ordinal<62){need(eq(q.exports.slice().sort(),Object.keys(q.definitions).sort()),"every core definition exported "+name);for(const[n,b]of Object.entries(q.definitions))need(b===current.definitions[n],"complete actual emitted body "+n);}
 for(const n of q.exports){need(!Object.hasOwn(providers,n),"unique global export "+n);providers[n]={unit:name,signature:q.signatures[n]};}
 unitRoster.push(row);parsedUnits.push(q);unitCalls.push({name,...cs});allCalls+=cs.all_calls;externalCalls+=cs.external_calls;totalDefinitions+=q.functions;
 if(ordinal>=61)newUnitSources[name]=raw;
 unitChecks.push({ordinal,name,original_ordinal:ordinal===62?61:ordinal<=60?ordinal:null,original_source:ordinal===62?oldRows[61].source:ordinal<=60?oldRows[ordinal].source:null,current_source:row.source,complete_old_unit_unchanged:ordinal<=60,new_core_helper_unit:ordinal===61,complete_owner_replacement:ordinal===62,functions:row.functions,signatures:row.signatures,blocks:row.blocks,instructions:row.instructions,complete_defined_function_order:row.complete_defined_function_order,all_source_limits_checked:true});
}
need(unitRoster.length===63&&totalDefinitions===3473&&Object.keys(providers).length===3456,"complete63 objects/3473 native definitions/3456 exports");
need(allCalls===38827&&externalCalls===32249&&externalCalls<32768,"full source-call prediction within original strict32768 bound");
const helperCalls=unitCalls[61],newOwnerCalls=unitCalls[62],oldOwnerCalls=calls(oldOwnerParsed);
need(helperCalls.all_calls===122&&helperCalls.external_calls===116&&newOwnerCalls.all_calls-oldOwnerCalls.all_calls===4&&newOwnerCalls.external_calls-oldOwnerCalls.external_calls===4,"complete isolated helper and Owner call delta");
const deps={};let importsChecked=0;
for(let i=0;i<unitRoster.length;i++){const row=unitRoster[i],q=parsedUnits[i],d=new Set();for(const[n,sig]of Object.entries(q.imports)){need(Object.hasOwn(providers,n)&&providers[n].unit!==row.name&&eq(providers[n].signature,sig),"entire imported ABI/effects/provider "+row.name+" -> "+n);d.add(providers[n].unit);importsChecked++;}deps[row.name]=[...d].sort();}
const done=new Set(),layers=[];while(done.size<63){const ready=unitRoster.map(r=>r.name).filter(n=>!done.has(n)&&deps[n].every(d=>done.has(d))).sort();need(ready.length>0,"complete63 module DAG");layers.push(ready);ready.forEach(n=>done.add(n));}
need(importsChecked===3861,"complete3861 imported ABI records");
const builderDerivation=derivation(input.complete_original_builder,[{label:"only Owner support SHA pin changes",before:'"owners": "4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"',after:'"owners": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"'}],"builder");
const builder=builderDerivation.complete_current;
need(builder.length===input.complete_original_builder.length,"entire builder same byte length");
const manifest={...oldPlan.manifest,name:"saved6-prefix-3445-v1",runtime:{...oldPlan.manifest.runtime,sha256:candidatePin.sha256,functions:current.functions,blocks:current.blocks,instructions:current.instructions},units:unitRoster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))};
const manifestRaw=pretty(manifest),plan=JSON.parse(input.complete_original_plan);
Object.assign(plan,{schema:"heptatorch.saved6-prefix-3445.complete-call-affinity-partition.v1",status:"SOURCE_PLAN_NATIVE_PENDING",source:candidatePin,prefix,manifest,manifest_raw:manifestRaw,manifest_identity:identity(manifestRaw),unit_roster:unitRoster,module_dependencies:deps,module_dependency_layers:layers,whole_original_topological_function_order:newOrder,complete_import_declarations_checked:importsChecked,complete_function_count:3445,total_native_defined_functions:totalDefinitions,global_exports:Object.keys(providers).length,units_planned:63,whole_original_support_units_unchanged:false,whole_rng_support_unit_unchanged:true,candidate_Owner_source:identity(newOwner),current_parser_builder:identity(builder),current_builder_support_pin_derivation:(({complete_current,...rest})=>rest)(builderDerivation),parent_plan:identity(input.complete_original_plan),parent_partitioner:identity(input.complete_original_partitioner),parent_complete_small_change:oldPlan.complete_small_change,actual_ELF_relocation_rows_received:false,source_call_prediction:{all_calls:allCalls,external_calls:externalCalls,linker_original_relocation_limit:32768,actual_ELF_rows_received:false},qualification:"HOLD"});
Object.assign(plan.dependency_constrained_regrouping,{complete_groups:groups,assignment:assigned,complete_call_sites:allCalls,predicted_external_call_sites:externalCalls,source_prediction_margin_to32768:32768-externalCalls,maximum_core_functions:Math.max(...unitRoster.slice(1,-1).map(r=>r.functions)),maximum_core_instructions:Math.max(...unitRoster.slice(1,-1).map(r=>r.instructions)),maximum_core_blocks:Math.max(...unitRoster.slice(1,-1).map(r=>r.blocks)),maximum_unit_signatures:Math.max(...unitRoster.map(r=>r.signatures)),maximum_source_bytes:Math.max(...unitRoster.map(r=>r.source.bytes))});
plan.complete_small_change={kind:"append-six-Saved6-core-helpers-and-exact-Owner",parent:parentPin,helpers:identity(helpers),added_core_functions:helperNames,new_core_group:60,new_core_unit:prefix+"_60",all3439_parent_bodies_and_ABIs_unchanged:true,all60_parent_groups_and_assignments_unchanged:true,unchanged_complete_unit_sources:61,old_Owner:identity(oldOwner),current_Owner:identity(newOwner),Owner_derivation:(({complete_current,...rest})=>rest)(OwnerDerivation),old_runtime_module_names_preserved_as_names_only:true,old_Int64_and_retained_error7_layers_preserved:true};
plan.grouping_method="Keep all sixty complete published Int643439 groups; append one group containing exactly the six new helpers in the unchanged DFS order.";
for(const n of ["Python_executed","compiler_executed","linker_executed","native_executed","Torch_executed"])plan[n]=false;
const planRaw=pretty(plan);
const pe=[];
const edit=(label,before,after)=>pe.push({label,before,after});
edit("whole new plan pin",'len(PLAN_RAW) == 1694631 and build.sha(PLAN_RAW) == "8711ecd2653b7ed9139564827ff1ea53639414f006ec8a9038b0a65addcd576b"','len(PLAN_RAW) == '+planRaw.length+' and build.sha(PLAN_RAW) == "'+identity(planRaw).sha256+'"');
edit("precise new profile label",'"whole frozen complete3439 retained Bool ordinary57 and Int64 affinity plan"','"whole frozen complete3445 Saved6 prefix append-only partition plan"');
edit("isolated plan schema",'"heptatorch.retained-bool-ordinary57-int64-3439.complete-call-affinity-partition.v1"','"heptatorch.saved6-prefix-3445.complete-call-affinity-partition.v1"');
edit("exact new source identity",'PLAN["source"] == '+JSON.stringify(parentPin),'PLAN["source"] == '+JSON.stringify(candidatePin));
edit("all functions and63 objects",'PLAN["complete_function_count"] == 3439 and PLAN["units_planned"] == 62','PLAN["complete_function_count"] == 3445 and PLAN["units_planned"] == 63');
edit("all native definitions",'PLAN["total_native_defined_functions"] == 3467','PLAN["total_native_defined_functions"] == 3473');
edit("one appended core group",'isinstance(frozen, list) and len(frozen) == 60','isinstance(frozen, list) and len(frozen) == 61');
edit("precise grouping description",'"complete sixty nonempty frozen groups"','"complete sixty original groups and one new six-helper group"');
edit("all complete core assignments",'set(assigned) == set(core) and len(assigned) == 3439','set(assigned) == set(core) and len(assigned) == 3445');
edit("full unit output census",'len(units) == len(PLAN["unit_roster"]) == 62','len(units) == len(PLAN["unit_roster"]) == 63');
edit("full function and call census",'total_definitions == 3467 and total_calls == 38701','total_definitions == 3473 and total_calls == 38827');
edit("new source-call census with same strict bound",'external_calls == 32129 and external_calls < 32768','external_calls == 32249 and external_calls < 32768');
const partitionDerivation=derivation(input.complete_original_partitioner,pe,"portable partitioner"),partitioner=partitionDerivation.complete_current;
const helperBindings=helperNames.map(n=>({name:n,source:identity(current.definitions[n]),ABI:current.signatures[n],direct_callees:current.calls[n],group:60}));
const report={schema:"heptatorch.saved6-prefix-3445.partition-source-review.v1",status:"PASS_COMPLETE_SOURCE_EMISSION_AND_REPARSE_ONLY",qualification:"HOLD",source:candidatePin,parent:parentPin,source_publication:"4a9fcb8c",original_plan:identity(input.complete_original_plan),plan:identity(planRaw),partitioner:identity(partitioner),builder:identity(builder),original_parser_segment:identity(originalParser),all62_original_units_reproduced:true,all63_current_units_emitted_and_reparsed:true,all3439_parent_bodies_ABIs_and_definition_order_unchanged:true,all60_original_groups_assignments_and_unit_bytes_unchanged:true,all3445_current_core_bodies_bound:true,whole_rng_unchanged:true,Owner_three_edits_bound:true,Owner_original_definitions:10,Owner_current_imports:Object.keys(newOwnerParsed.imports).length,whole_source_append_inverse:true,helper_bindings:helperBindings,unit_checks:unitChecks,complete_unit_call_census:unitCalls,complete_import_declarations_checked:importsChecked,module_dependencies:deps,module_dependency_layers:layers,original_source_calls:{all_calls:oldCalls,external_calls:oldExternal},source_call_prediction:plan.source_call_prediction,helper_call_delta:{all_calls:helperCalls.all_calls,external_calls:helperCalls.external_calls},Owner_call_delta:{all_calls:newOwnerCalls.all_calls-oldOwnerCalls.all_calls,external_calls:newOwnerCalls.external_calls-oldOwnerCalls.external_calls},source_prediction_margin_to32768:32768-externalCalls,original_limits:limits,original_packing_thresholds:oldPlan.dependency_constrained_regrouping.unchanged_group_thresholds,maximum_source_metrics:Object.fromEntries(Object.entries(plan.dependency_constrained_regrouping).filter(([k])=>k.startsWith("maximum_"))),builder_only_Owner_support_pin_changed:true,partitioner_edit_count:partitionDerivation.edits.length,actual_ELF_relocations_received:false,object_bytes_link_image_stack_measurements_pending:true,all_original_dynamic_limits_unchanged:true,Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,previous_runtime_failures_and_successes_not_transferred:true,check_count:count,first_complete_check_labels:firstChecks};
return{plan,complete_plan:planRaw,complete_partitioner:partitioner,complete_builder:builder,complete_manifest:manifestRaw,complete_helpers:helpers,complete_Owner:newOwner,complete_rng:input.complete_rng,complete_new_unit_sources:newUnitSources,partition_derivation:(({complete_current,...rest})=>rest)(partitionDerivation),builder_derivation:(({complete_current,...rest})=>rest)(builderDerivation),Owner_derivation:(({complete_current,...rest})=>rest)(OwnerDerivation),report};
}
