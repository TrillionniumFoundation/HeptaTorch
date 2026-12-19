function buildRetainedBoolOrdinaryInt64Exact3439Plan(combined,parent,input,identity){
"use strict";
let checkCount=0;const checks=[],need=(v,m)=>{if(!v)throw Error("retained Bool ordinary57 Int64 exact3439 plan: "+m);checkCount++;if(checks.length<500)checks.push(m);};
const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),pretty=v=>JSON.stringify(canonical(v),null,2)+"\n";
const pin=(raw,p,label)=>{need(typeof raw==="string"&&eq(identity(raw),p),"complete source pin: "+label);return raw;};
const oldPlan=JSON.parse(pin(input.complete_original_plan,{bytes:1694410,sha256:"b80e696dcac08e79a47c0f2fd80a687ae5e7c8d6117f0e32fb79b442a57341d7"},"published retained Bool ordinary57 full62 plan"));
pin(parent,{bytes:11299471,sha256:"e4c81b5cb6a2483aa82779ec85f02ef919bd1a6905d672f1f936ec4cd8851894"},"whole published retained3439 parent");
need(eq(identity(parent),oldPlan.source),"parent equals entire frozen plan source");
pin(input.complete_before_target,{bytes:1976,sha256:"a01990a2128719007bacc14a714a3ce893181b0328c402c3dcf0c53220a80ac2"},"complete original Int64 argument gateway");
pin(input.complete_after_target,{bytes:2474,sha256:"6a851dd2e822c035fe22a7cdca43ffa04c8d7eceeccc31b3c38142beee05fe17"},"complete published Int64 argument replacement");
pin(input.complete_original_partitioner,{bytes:11549,sha256:"96e67a82141908d0d881de5e6dfa8d4aac29a2c3a0e2e9c6925a35023b952ba0"},"whole published3439 partitioner");
pin(input.complete_original_builder,{bytes:18770,sha256:"06bb7b0bda41dae02b7160ec22f933914f45fb64bf1b487e4a7cfe7fec8acd60"},"whole published3439 builder with exact candidate Owner pin");
pin(input.complete_rng,{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},"whole independent original rng03");
pin(input.complete_owners,{bytes:23247,sha256:"4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"},"whole unchanged retained candidate Owner");
pin(input.complete_candidate_owners,{bytes:23247,sha256:"4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"},"same exact Owner module");
const target="ranknmm_restore_v1_previous_argument";
need(parent.split(input.complete_before_target).length===2&&combined===parent.replace(input.complete_before_target,input.complete_after_target)&&identity(combined).bytes===11299969,"entire exact one-body current3439 graft");
need(combined.split(input.complete_after_target).length===2&&combined.replace(input.complete_after_target,input.complete_before_target)===parent,"whole parent inverse without omitted source");
need(input.complete_composition_report.status==="PASS_WHOLE_SOURCE_ONLY_EXACT_ONE_BODY_COMPOSITION"&&eq(input.complete_composition_report.source,identity(combined))&&input.complete_composition_report.complete_retained_dependency_count===532,"whole separately checked composition and532 retained dependencies");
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

const old=parse(parent),current=parse(combined),rng=parse(input.complete_rng,true),owners=parse(input.complete_owners,true),newOwners=parse(input.complete_candidate_owners,true);
const targetGroup=oldPlan.dependency_constrained_regrouping.assignment[target];
need(Number.isInteger(targetGroup)&&targetGroup===13,"original fixed argument-gateway group13");
need(old.functions===3439&&current.functions===3439&&eq(Object.keys(current.definitions),Object.keys(old.definitions)),"all3439 complete function names and order preserved");
for(const n of Object.keys(old.definitions)){
 need(eq(old.signatures[n],current.signatures[n]),"all original core ABI and effects "+n);
 need(n===target?old.definitions[n]===input.complete_before_target&&current.definitions[n]===input.complete_after_target:old.definitions[n]===current.definitions[n],"entire one-body or unchanged core definition "+n);
}
need(input.complete_owners===input.complete_candidate_owners&&owners.functions===10&&newOwners.functions===10,"all literal Owner bytes and ten definitions unchanged");
const external=new Set(rng.exports);
function topology(parsed){const ordered=[],done=new Set(),active=new Set();function visit(n){if(external.has(n))return;need(Object.hasOwn(parsed.definitions,n)&&!active.has(n),"known acyclic original DFS "+n);if(done.has(n))return;active.add(n);for(const c of [...parsed.calls[n]].sort())visit(c);active.delete(n);done.add(n);ordered.push(n);}for(const n of Object.keys(parsed.definitions))visit(n);need(ordered.length===parsed.functions,"whole DFS covers every core");return ordered;}
const oldOrder=topology(old),newOrder=topology(current);
need(eq(oldOrder,oldPlan.whole_original_topological_function_order),"entire published parent DFS reproduced");
const oldGroups=oldPlan.dependency_constrained_regrouping.complete_groups,positions=Object.fromEntries(newOrder.map((n,i)=>[n,i]));
const groups=oldGroups.map(g=>[...g]),assigned={};
need(groups.length===60&&eq(newOrder,oldOrder),"original sixty core groups and full original DFS order");
groups.forEach((g,i)=>{
 need(g.length>0&&g.length<=65&&new Set(g).size===g.length&&eq(g,oldGroups[i])&&eq(g,[...g].sort((a,b)=>positions[a]-positions[b])),"whole original membership and topological order "+i);
 for(const n of g){need(!Object.hasOwn(assigned,n),"unique complete group owner "+n);assigned[n]=i;}
 const ni=g.reduce((a,n)=>a+current.definitions[n].split(" = ").length-1,0),nb=g.reduce((a,n)=>a+(current.definitions[n].match(/^block /gm)||[]).length,0),called=new Set(g.flatMap(n=>current.calls[n]));
 need(ni<=3600&&nb<=1000&&new Set([...g,...called]).size<=limits.functions,"all original frozen packing thresholds "+i);
});
need(Object.keys(assigned).length===3439&&eq(assigned,oldPlan.dependency_constrained_regrouping.assignment),"every original assignment retained");
for(const[n,i]of Object.entries(assigned))for(const c of current.calls[n])need(external.has(c)||assigned[c]<=i,"all module dependencies precede caller "+n+" -> "+c);
function emit(parsed,g,name){const local=new Set(g),calls=new Set(g.flatMap(n=>parsed.calls[n])),declarations=[...calls].filter(n=>!local.has(n)).sort().map(n=>{const body=external.has(n)?rng.definitions[n]:parsed.definitions[n];need(typeof body==="string","full independent or core callee "+n);return body.slice(0,body.indexOf("\n")).replace(/ entry\(\w+\)$/," external()")+"\n";});return "hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+g.join(",")+")\n"+declarations.join("")+g.map(n=>parsed.definitions[n]).join("");}
function fact(name,raw,p){return{name,path:"units/"+name+".hepta",source:identity(raw),functions:p.functions,signatures:Object.keys(p.signatures).length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:p.imports,complete_defined_function_order:Object.keys(p.definitions)};}

const unitRoster=[],changedUnits={},unitChecks=[],providers={},unitParsed=[],completeUnits=[];let allCalls=0,externalCalls=0,totalDefinitions=0,oldCalls=0,oldExternalCalls=0;
for(let ordinal=0;ordinal<62;ordinal++){
 const wanted=oldPlan.unit_roster[ordinal],oldSupport=ordinal===0?input.complete_rng:ordinal===61?input.complete_owners:null,newSupport=ordinal===0?input.complete_rng:ordinal===61?input.complete_candidate_owners:null;
 const oldRaw=oldSupport??emit(old,oldGroups[ordinal-1],wanted.name),oldParsed=parse(oldRaw,true);
 need(eq(fact(wanted.name,oldRaw,oldParsed),wanted),"every complete original unit exactly reproduced "+wanted.name);
 const raw=newSupport??emit(current,groups[ordinal-1],wanted.name),p=parse(raw,true),row=fact(wanted.name,raw,p);
 if(!newSupport){need(eq([...p.exports].sort(),Object.keys(p.definitions).sort()),"all current core definitions exported "+wanted.name);for(const[n,b]of Object.entries(p.definitions))need(b===current.definitions[n],"entire current core body reproduced "+n);}
 for(const n of p.exports){need(!Object.hasOwn(providers,n),"unique module-qualified export "+n);providers[n]={unit:wanted.name,signature:p.signatures[n]};}
 function count(parsed){let all=0,outside=0;for(const body of Object.values(parsed.definitions)){const targets=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);need(targets.length===body.split(" = call(").length-1,"every module-qualified call consumed");all+=targets.length;outside+=targets.filter(n=>!Object.hasOwn(parsed.definitions,n)).length;}return[all,outside];}
 const oc=count(oldParsed),nc=count(p);oldCalls+=oc[0];oldExternalCalls+=oc[1];allCalls+=nc[0];externalCalls+=nc[1];totalDefinitions+=p.functions;
 unitRoster.push(row);unitParsed.push(p);completeUnits.push({name:wanted.name,source:row.source,complete_source:raw});
 const changed=raw!==oldRaw;if(changed)changedUnits[wanted.name]={ordinal,complete_original:oldRaw,complete_current:raw,original:wanted,current:row};
 unitChecks.push({ordinal,name:wanted.name,original_source:wanted.source,current_source:row.source,whole_bytes_unchanged:!changed,all_original_defined_ABIs_preserved:Object.keys(oldParsed.definitions).every(n=>eq(oldParsed.signatures[n],p.signatures[n])),old_defined_order:Object.keys(oldParsed.definitions),current_defined_order:Object.keys(p.definitions),all_current_bodies_exact:true});
}
need(oldCalls===oldPlan.dependency_constrained_regrouping.complete_call_sites&&oldExternalCalls===oldPlan.dependency_constrained_regrouping.predicted_external_call_sites,"entire original source call census independently reproduced");
const countCalls=raw=>raw.split(" = call(").length-1;
need(countCalls(input.complete_after_target)-countCalls(input.complete_before_target)===2&&allCalls===oldCalls+2,"exact full source-call increase from two argument-rank reads");
need(totalDefinitions===3467&&Object.keys(providers).length===3450&&unitRoster.length===62,"complete62 units/3467 native definitions/3450 exports");
need(oldCalls===38699&&oldExternalCalls===32127&&allCalls===38701&&externalCalls===32129,"complete current and derived source-call census");
need(externalCalls<32768,"source-call prediction below unchanged linker bound, not actual ELF");
need(eq(Object.keys(changedUnits),[oldPlan.unit_roster[targetGroup+1].name]),"only complete group13 unit changes, all61 others exact");
need(eq(unitRoster[targetGroup+1].imports,oldPlan.unit_roster[targetGroup+1].imports)&&unitRoster[targetGroup+1].signatures===oldPlan.unit_roster[targetGroup+1].signatures,"both dptr/getw already imported with identical ABI and signature count");
const dependencies={};for(let i=0;i<unitRoster.length;i++){const row=unitRoster[i],p=unitParsed[i],d=new Set();for(const[n,sig]of Object.entries(p.imports)){need(Object.hasOwn(providers,n)&&providers[n].unit!==row.name&&eq(providers[n].signature,sig),"entire imported ABI/provider "+row.name+" -> "+n);d.add(providers[n].unit);}dependencies[row.name]=[...d].sort();}
const done=new Set(),layers=[];while(done.size<62){const ready=unitRoster.map(x=>x.name).filter(n=>!done.has(n)&&dependencies[n].every(d=>done.has(d))).sort();need(ready.length>0,"entire62 module dependency DAG");layers.push(ready);ready.forEach(n=>done.add(n));}
const builder=input.complete_original_builder;
const builderDerivation={original:identity(builder),derived:identity(builder),edits:[],whole_global_inverse:true,whole_coordinate_inverse:true,entire_builder_unchanged:true,retained_Owner_support_pin_unchanged:true,parser_and_every_original_tool_limit_unchanged:true};
const manifest={...oldPlan.manifest,name:"retained-bool-ordinary57-int64-3439-v1",runtime:{...oldPlan.manifest.runtime,sha256:identity(combined).sha256,functions:current.functions,blocks:current.blocks,instructions:current.instructions},units:unitRoster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))};
const manifestRaw=pretty(manifest),plan=JSON.parse(input.complete_original_plan);
plan.schema="heptatorch.retained-bool-ordinary57-int64-3439.complete-call-affinity-partition.v1";plan.status="SOURCE_PLAN_NATIVE_PENDING";plan.source=identity(combined);plan.manifest=manifest;plan.manifest_raw=manifestRaw;plan.manifest_identity=identity(manifestRaw);plan.unit_roster=unitRoster;plan.module_dependencies=dependencies;plan.module_dependency_layers=layers;plan.whole_original_topological_function_order=newOrder;plan.complete_import_declarations_checked=unitRoster.reduce((a,r)=>a+Object.keys(r.imports).length,0);
plan.complete_function_count=3439;plan.total_native_defined_functions=totalDefinitions;plan.global_exports=Object.keys(providers).length;plan.whole_original_support_units_unchanged=true;plan.whole_rng_support_unit_unchanged=true;plan.candidate_Owner_source=identity(input.complete_candidate_owners);plan.current_parser_builder=identity(builder);plan.current_builder_support_pin_derivation=builderDerivation;
plan.dependency_constrained_regrouping.complete_groups=groups;plan.dependency_constrained_regrouping.assignment=assigned;
plan.dependency_constrained_regrouping.complete_call_sites=allCalls;plan.dependency_constrained_regrouping.predicted_external_call_sites=externalCalls;plan.dependency_constrained_regrouping.source_prediction_margin_to32768=32768-externalCalls;
plan.dependency_constrained_regrouping.maximum_core_functions=Math.max(...unitRoster.slice(1,-1).map(r=>r.functions));plan.dependency_constrained_regrouping.maximum_core_instructions=Math.max(...unitRoster.slice(1,-1).map(r=>r.instructions));plan.dependency_constrained_regrouping.maximum_core_blocks=Math.max(...unitRoster.slice(1,-1).map(r=>r.blocks));plan.dependency_constrained_regrouping.maximum_unit_signatures=Math.max(...unitRoster.map(r=>r.signatures));plan.dependency_constrained_regrouping.maximum_source_bytes=Math.max(...unitRoster.map(r=>r.source.bytes));
plan.parent_plan=identity(input.complete_original_plan);plan.parent_partitioner=identity(input.complete_original_partitioner);plan.parent_complete_small_change=oldPlan.complete_small_change;
plan.complete_small_change={kind:"one-whole-Int64-argument-gateway",target,before:identity(input.complete_before_target),after:identity(input.complete_after_target),added_core_functions:[],target_group:targetGroup,all3438_other_parent_bodies_unchanged:true,all3439_parent_ABIs_and_group_assignments_unchanged:true,old_Owner:identity(input.complete_owners),current_Owner:identity(input.complete_candidate_owners),literal_Owner_bytes_unchanged:true,changed_unit_names:Object.keys(changedUnits),unchanged_complete_unit_sources:61,old_runtime_module_names_preserved_as_names_only:true};
plan.actual_ELF_relocation_rows_received=false;
const planRaw=pretty(plan),edits=[];let partition=input.complete_original_partitioner;
function replace(before,after){need(before!==after&&partition.split(before).length===2,"unique whole partition edit");const at=partition.indexOf(before),prior=partition;partition=partition.replace(before,after);edits.push({at,before,after,before_source:identity(prior),after_source:identity(partition)});}
replace('len(PLAN_RAW) == 1694410 and build.sha(PLAN_RAW) == "b80e696dcac08e79a47c0f2fd80a687ae5e7c8d6117f0e32fb79b442a57341d7"','len(PLAN_RAW) == '+planRaw.length+' and build.sha(PLAN_RAW) == "'+identity(planRaw).sha256+'"');
replace('"whole frozen complete3439 retained Bool and ordinary57 affinity plan"','"whole frozen complete3439 retained Bool ordinary57 and Int64 affinity plan"');
replace('"heptatorch.retained-bool-ordinary57-3439.complete-call-affinity-partition.v1"','"heptatorch.retained-bool-ordinary57-int64-3439.complete-call-affinity-partition.v1"');
replace('PLAN["source"] == {"bytes":11299471,"sha256":"e4c81b5cb6a2483aa82779ec85f02ef919bd1a6905d672f1f936ec4cd8851894"}','PLAN["source"] == '+JSON.stringify(identity(combined)));
replace('total_definitions == 3467 and total_calls == 38699','total_definitions == 3467 and total_calls == '+allCalls);
replace('external_calls == 32127 and external_calls < 32768','external_calls == '+externalCalls+' and external_calls < 32768');
let gi=partition,ci=partition;for(const e of edits.slice().reverse()){need(gi.split(e.after).length===2&&ci.slice(e.at, e.at+e.after.length)===e.after,"complete partition inverse intervals");gi=gi.replace(e.after,e.before);ci=ci.slice(0,e.at)+e.before+ci.slice(e.at+e.after.length);need(gi===ci&&eq(identity(gi),e.before_source),"whole partition stage inverse identity");}need(gi===input.complete_original_partitioner&&ci===input.complete_original_partitioner,"entire original partitioner recovered twice");
const report={schema:"heptatorch.retained-bool-ordinary57-int64-3439.affinity62.source-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_EMISSION_AND_REPARSE_ONLY",source:identity(combined),parent:identity(parent),plan:identity(planRaw),partitioner:identity(partition),original_builder:identity(input.complete_original_builder),current_builder:identity(builder),original_limits:limits,original_packing_thresholds:{core_functions:65,instructions:3600,blocks:1000},all62_original_units_reproduced:true,all62_current_units_emitted_and_reparsed:true,all3439_current_function_bodies_bound:true,all3438_other_parent_bodies_preserved:true,all3439_parent_ABIs_and_assignments_preserved:true,whole_rng_bytes_unchanged:true,whole_Owner_bytes_unchanged:true,candidate_Owner_exact:identity(input.complete_candidate_owners),Owner_imports:Object.keys(newOwners.imports).length,changed_units:Object.values(changedUnits).map(x=>({ordinal:x.ordinal,name:x.current.name,original:x.original.source,current:x.current.source,old_signatures:x.original.signatures,current_signatures:x.current.signatures})),unit_checks:unitChecks,source_call_sites:allCalls,old_source_call_sites:oldCalls,predicted_external_source_call_sites:externalCalls,old_predicted_external_source_call_sites:oldExternalCalls,unchanged32768_prediction_margin:32768-externalCalls,complete_import_declarations_checked:plan.complete_import_declarations_checked,module_dependencies:dependencies,module_dependency_layers:layers,source_prediction_is_not_actual_ELF:true,check_count:checkCount,first_complete_check_labels:checks,Python_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,pending_original3439_native_run_unchanged:true,Bool25_CI_application_step_failure_preserved:true,Bool25_native_execution_unknown:true,retained_source_execution_not_transferred:true,published_Int64_argument_patch_applied:true,qualification:"HOLD"};
return{plan,complete_plan:planRaw,complete_partitioner:partition,complete_builder:builder,complete_original_builder:input.complete_original_builder,complete_changed_units:changedUnits,complete_units:completeUnits,partition_derivation:{original:identity(input.complete_original_partitioner),current:identity(partition),edits,whole_global_inverse:true,whole_coordinate_inverse:true},builder_derivation:builderDerivation,report};
}

