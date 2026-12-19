async function compose3908DptrInlineStream(input,U,readBlob,onFile,onEvent){
"use strict";
const N=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),lex=(a,b)=>a<b?-1:a>b?1:0,clean=p=>({bytes:p.bytes,sha256:p.sha256}),received=[],files=[];
N(typeof readBlob==="function"&&typeof onFile==="function","complete immutable source reader and durable sink");
async function get(p,label){const blob=p.blob||p.blob_sha;N(/^[0-9a-f]{40}$/.test(blob),"fixed source blob "+label);const raw=await readBlob(blob);N(typeof raw==="string"&&same(U.identity(raw),clean(p)),"entire immutable source input "+label);received.push({label,blob,...clean(p)});return raw;}
async function save(path,raw,extra){const id=U.identity(raw),p=await onFile({path,raw,identity:id,...extra});N(p&&p.whole_readback===true&&same(clean(p),id),"whole persisted output "+path);const row={path,...p,...extra};files.push(row);return row;}
const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort(lex).map(k=>[k,stable(x[k])])):x,json=x=>JSON.stringify(stable(x),null,2)+"\n";
const factsRaw=await get(input.facts,"complete original3908 facts"),planRaw=await get(input.plan,"complete original3908 plan"),indexRaw=await get(input.source_index,"complete original3908 source index");
N(same(U.identity(factsRaw),{bytes:3886216,sha256:"0ba26d659c82a16c3c64ef6c4883be4931a902030f28e264eaea6e66c6f630d6"})&&same(U.identity(planRaw),{bytes:2410378,sha256:"8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"}),"fixed current3908 parent metadata");
const F=JSON.parse(factsRaw),P=JSON.parse(planRaw),I=JSON.parse(indexRaw),byName=new Map(F.core.map(x=>[x.name,x])),scopeFacts={aggregate:byName},providers=new Map(F.core.map(x=>[x.name,"aggregate"]));
N(same(F.source,P.source)&&same(P.source,I.source)&&F.core.length===3908&&P.unit_roster.length===64&&P.total_call_sites===43583&&P.predicted_external_call_sites===32732,"complete3908 parent source and population");
const parserRaw=await get(input.parser,"whole original scoped parser"),streamRaw=await get(input.stream_identity,"bounded ASCII identity implementation"),unitCheckpoint=JSON.parse(await get(input.unit_checkpoint,"complete24 unit source checkpoint"));
N(same(U.identity(parserRaw),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"})&&same(U.identity(streamRaw),{bytes:2653,sha256:"fcb75da4b2e60615ca37f938ee989d1a8a3a81d28af22e9fbae9d7e64f23e8f4"}),"unchanged exact parser and reviewed complete streaming identity");
const S=new Function(parserRaw+"\nreturn createScopedSupportReview;")()(U.identity),H=new Function(streamRaw)(),rows=unitCheckpoint.complete_output_rows;
N(unitCheckpoint.completed_units===24&&unitCheckpoint.selected_calls===1061&&rows.length===24&&new Set(rows.map(x=>x.unit)).size===24,"all actual24 unit source results");
const originalHeaderBytes=P.source.bytes-F.core.reduce((n,r)=>n+r.body.bytes,0);
N(originalHeaderBytes>0&&originalHeaderBytes<256&&F.core.every((r,i)=>r.ordinal===i),"complete original function byte partition");
const unitByName=new Map(P.unit_roster.map(x=>[x.name,x])),bodyEdits=new Map(),newBodies=new Map(),unitUpdates=new Map(),newMetrics=new Map(),unitReports=[],supportRaws={},coreLocations=new Map();
P.unit_roster.slice(1,-1).forEach((u,i)=>u.complete_defined_function_order.forEach(n=>{N(byName.has(n)&&!coreLocations.has(n),"unique complete original core placement");coreLocations.set(n,i+1);}));
N(coreLocations.size===3908,"every original core function placed once");
for(const s of F.support){const map=new Map(s.definitions.map(r=>[r.name,r]));scopeFacts[s.name]=map;for(const n of s.exports){N(!providers.has(n),"unique complete support export");providers.set(n,s.name);}const up=P.unit_storage_receipts.find(x=>x.name===s.name),raw=await get(up,"whole unchanged support "+s.name),q=S.parse(raw,true);
 N(same(U.identity(raw),s.source)&&same(Object.keys(q.definitions),s.complete_defined_function_order)&&same(q.exports,s.exports)&&same(stable(q.imports),stable(s.imports)),"whole original support source/interface "+s.name);
 for(const r of s.definitions)N(same(U.identity(q.definitions[r.name]),r.body)&&same(q.signatures[r.name],r.ABI),"every complete unchanged support body "+s.name+"::"+r.name);
 supportRaws[s.name]={raw,parsed:q};
}
const dptr=byName.get("dptr"),expectedTemplate="fn dptr(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = const() {\"value\":4096}\n  v3:u64 = const() {\"value\":8}\n  v4:u64 = int.shr.checked(v1,v3)\n  v5:u64 = int.mul.wrap(v4,v3)\n  v6:u64 = int.add.wrap(v2,v5)\n  v7:u64 = call(v0,v6) {\"function\":\"getw\"}\n  v8:u64 = const() {\"value\":255}\n  v9:u64 = bit.and(v1,v8)\n  v10:u64 = const() {\"value\":672}\n  v11:u64 = int.mul.wrap(v9,v10)\n  v12:u64 = int.add.wrap(v7,v11)\n  ret(v12)\nend\n";
N(same(U.identity(expectedTemplate),dptr.body),"entire exact primitive address helper");
const template=expectedTemplate.split("\n").filter(l=>l.startsWith("  ")&&!l.startsWith("  ret("));
for(const row of rows){
 const original=unitByName.get(row.unit);N(original&&same(original.source,clean(row.original)),"whole parent unit input binding");
 const raw=await get(row.source,"whole emitted current unit "+row.unit),report=JSON.parse(await get(row.report,"whole unit transform "+row.unit)),metrics=JSON.parse(await get(row.facts,"whole actual unit facts "+row.unit)),q=S.parse(raw,true);
 N(report.unit===row.unit&&same(report.complete_original_source,original.source)&&same(report.complete_candidate_source,U.identity(raw))&&same(report.original_core_function_order,original.complete_defined_function_order),"complete transform unit identity and order");
 N(same(q.exports,original.exports)&&same(Object.keys(q.definitions),original.complete_defined_function_order)&&same(metrics.map(r=>r.name),original.complete_defined_function_order),"no core additions/deletions/private definitions");
 N(q.functions===original.functions&&q.blocks===original.blocks&&q.instructions===original.instructions+10*report.selected_dptr_calls&&q.instructions<=3600&&q.blocks<=1000&&q.functions<=65,"all original unit packing bounds");
 N(Object.keys(q.signatures).length===report.signatures_after&&Object.keys(q.signatures).length<=256&&same(U.identity(report.complete_dptr_source),dptr.body),"whole actual signatures and fixed template");
 const wrapper=original.complete_defined_function_order.filter(n=>/^main3884calls_getw_[0-9]{2}$/.test(n));N(wrapper.length===1,"one existing local forwarder");
 N(q.definitions[wrapper[0]]===report.complete_existing_forwarder_source&&same(U.identity(q.definitions[wrapper[0]]),byName.get(wrapper[0]).body),"complete existing local one-call forwarder unchanged");
 const changed=new Map(report.complete_body_edits.map(e=>[e.name,e]));N(changed.size===report.complete_body_edits.length,"unique whole edited bodies");
 for(const m of metrics){const rawBody=q.definitions[m.name],old=byName.get(m.name);N(old&&same(U.identity(rawBody),m.body)&&same(q.signatures[m.name],old.ABI)&&m.blocks===old.blocks&&m.instructions===rawBody.split(" = ").length-1,"entire re-read unit body/ABI/cost "+m.name);
  N(!newMetrics.has(m.name),"unit fact appears only once");newMetrics.set(m.name,m);
  if(changed.has(m.name)){const e=changed.get(m.name);N(!bodyEdits.has(m.name)&&same(e.before,old.body)&&same(e.after,m.body)&&e.ordinal===old.ordinal,"unique exact edited-body identities");
   for(const edit of e.complete_edits){const match=/^  ([A-Za-z_][A-Za-z_0-9]*):u64 = call\(([A-Za-z_][A-Za-z_0-9]*),([A-Za-z_][A-Za-z_0-9]*)\) \{"function"\s*:\s*"dptr"\}\n$/.exec(edit.before);N(match,"entire old typed call");
    const sub={v0:match[2],v1:match[3],v12:match[1]},base="dptrinline3908_v1_"+String(edit.call_ordinal).padStart(4,"0")+"_";for(let k=2;k<=11;k++)sub["v"+k]=base+"v"+k;
    N(same(sub,edit.complete_substitution)&&same(edit.arguments,[match[2],match[3]])&&edit.result===match[1],"exact capture-free operand substitution");
    const replacement=template.map(l=>l.replace(/\bv[0-9]+\b/g,n=>sub[n]).replace('{"function":"getw"}','{"function":"'+wrapper[0]+'"}')).join("\n")+"\n";N(replacement===edit.after,"all eleven actual replacement operations in original order");
   }
   bodyEdits.set(m.name,e);newBodies.set(m.name,rawBody);
  }else N(rawBody.includes("dptrinline3908_v1_")===false&&same(m.body,old.body)&&m.instructions===old.instructions&&same(m.calls,old.calls),"entire nonedited body preserved");
 }
 N(changed.size===report.complete_body_edits.length&&report.complete_body_edits.reduce((n,e)=>n+e.complete_edits.length,0)===report.selected_dptr_calls,"all per-unit substitutions covered");
 const updated={...original,source:U.identity(raw),signatures:Object.keys(q.signatures).length,instructions:q.instructions,imports:q.imports};
 unitUpdates.set(row.unit,{row:updated,storage:{...row.original,blob_sha:row.source.blob,bytes:row.source.bytes,sha256:row.source.sha256},report:row.report,source:row.source});
 unitReports.push({unit:row.unit,original:row.original,current:row.source,report:row.report,selected_dptr_calls:report.selected_dptr_calls,changed_functions:report.complete_body_edits.length});
 if(onEvent)await onEvent({stage:"unit_sources_bound",units:unitReports.length,changed_bodies:bodyEdits.size});
}
N(bodyEdits.size===642&&newBodies.size===642&&unitReports.reduce((n,r)=>n+r.selected_dptr_calls,0)===1061,"complete actual642 body/1061 instruction expansions");
const wholeOld=H.createASCIIIdentityStream(),wholeNew=H.createASCIIIdentityStream(),inverseCoordinate=H.createASCIIIdentityStream(),inverseLiteral=H.createASCIIIdentityStream(),parts=[],wholeBodyBindings=[],scopedNodes=[],afterFacts=[],bodyOffsets=[];
let sourceBuffer="",outputBuffer="",header=null,ordinal=0,originalOffset=0,newOffset=0,partOffset=0;
function validateBody(scope,name,body,fact){
 const q=S.parse("hia-asm.v1 hepta.hia.program.v8 dptr_inline_one\n"+body,false);N(q.functions===1&&Object.keys(q.definitions)[0]===name&&same(q.signatures[name],fact.ABI),"strict whole function envelope/ABI");
 const types=S.signatureTypes(body),slot=Math.max(0,Object.keys(types).length-1);N(slot<=2047,"original highest SSA slot bound");
 const definitions=Array.from(body.matchAll(/^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =/gm)).map(x=>x[1]),blocks=Array.from(body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)),blockMap=new Map(blocks.map(x=>[x[1],x[2]?x[2].split(","):[]])),params=blocks.flatMap(x=>x[2]?x[2].split(",").map(y=>y.split(":")[0]):[]);
 N(blockMap.size===blocks.length&&new Set(definitions.concat(params)).size===definitions.length+params.length&&blocks.every(x=>!x[2]||x[2].split(",").length<=16),"original exact SSA uniqueness and block parameter checks");
 const callees=new Map(),qualified=new Set();let siteCount=0;
 for(const line of body.split("\n")){
  if(line.startsWith("  jump ")||line.startsWith("  branch ")){const targets=Array.from(line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g));N(targets.length===(line.startsWith("  jump ")?1:2),"whole original branch/jump syntax");for(const t of targets)N(blockMap.has(t[1])&&blockMap.get(t[1]).length===(t[2]?t[2].split(",").length:0),"all exact block target arities");}
  if(!line.includes(" = call("))continue;
  const m=/^  ((?:[A-Za-z_][A-Za-z0-9_]*:[A-Za-z_][A-Za-z0-9_]*)(?:,[A-Za-z_][A-Za-z0-9_]*:[A-Za-z_][A-Za-z0-9_]*)*) = call\(([^)]*)\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"\}$/.exec(line);N(m,"whole typed call instruction");
  const targetScope=scopeFacts[scope].has(m[3])?scope:providers.get(m[3]);N(targetScope&&scopeFacts[targetScope].has(m[3]),"whole callee provider");const target=scopeFacts[targetScope].get(m[3]),args=m[2]?m[2].split(","):[];
  N(args.every(x=>Object.hasOwn(types,x))&&same(args.map(x=>types[x]),target.ABI[0])&&same(m[1].split(",").map(x=>x.split(":")[1]),target.ABI[1]),"actual complete call/result ABI");
  if(scope!=="aggregate"&&targetScope!==scope)N(same(F.support.find(s=>s.name===scope).imports[m[3]],target.ABI),"exact unchanged support import ABI");
  callees.set(m[3],(callees.get(m[3])||0)+1);qualified.add(targetScope+"::"+m[3]);siteCount++;
 }
 const callRows=Array.from(callees).sort((a,b)=>lex(a[0],b[0]));
 const row={...fact,body:U.identity(body),blocks:q.blocks,instructions:q.instructions,calls:callRows,call_sites:siteCount};
 scopedNodes.push({scope,name,source:row.body,ABI:row.ABI,complete_callees:Array.from(qualified).sort(lex),call_sites:siteCount,highest_ssa_slot:slot,blocks:q.blocks,instructions:q.instructions});
 return row;
}
async function emit(raw){wholeNew.update(raw);outputBuffer+=raw;while(outputBuffer.length>=3000000){const piece=outputBuffer.slice(0,3000000);outputBuffer=outputBuffer.slice(3000000);const r=await save("source/aggregate.part-"+parts.length+".hepta",piece,{kind:"aggregate-source",ordinal:parts.length,offset:partOffset});parts.push(r);partOffset+=piece.length;}}
for(let i=0;i<I.source_parts.length;i++){
 const p=I.source_parts[i];N(p.ordinal===i&&p.offset===originalOffset+sourceBuffer.length,"all complete original contiguous source parts");
 const raw=await get(p,"whole original aggregate part"+i);N(!/[^\x00-\x7f]/.test(raw),"complete original ASCII source part");wholeOld.update(raw);sourceBuffer+=raw;
 if(header===null){N(sourceBuffer.length>=originalHeaderBytes,"complete original aggregate header");header=sourceBuffer.slice(0,originalHeaderBytes);N(/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n$/.test(header),"exact original standalone source header");sourceBuffer=sourceBuffer.slice(originalHeaderBytes);originalOffset+=header.length;newOffset+=header.length;inverseCoordinate.update(header);inverseLiteral.update(header);await emit(header);}
 while(ordinal<F.core.length&&sourceBuffer.length>=F.core[ordinal].body.bytes){
  const fact=F.core[ordinal],before=sourceBuffer.slice(0,fact.body.bytes);sourceBuffer=sourceBuffer.slice(fact.body.bytes);N(same(U.identity(before),fact.body)&&before.startsWith(fact.header)&&!before.includes("dptrinline3908_v1_"),"every complete original function and source offset");
  const edit=bodyEdits.get(fact.name);let after=before,coordinate=before,literal=before;
  if(edit){let cursor=0,shift=0;const pieces=[];for(const e of edit.complete_edits){N(e.before_offset>=cursor&&e.after_offset===e.before_offset+shift&&before.slice(e.before_offset,e.before_offset+e.before.length)===e.before,"actual complete before-image and both coordinates");pieces.push(before.slice(cursor,e.before_offset),e.after);cursor=e.before_offset+e.before.length;shift+=e.after.length-e.before.length;}pieces.push(before.slice(cursor));after=pieces.join("");
   N(after===newBodies.get(fact.name)&&same(U.identity(after),edit.after),"aggregate body literal-equals entire actually emitted unit body");
   coordinate=after;for(const e of [...edit.complete_edits].reverse()){N(coordinate.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"whole source coordinate before-image");coordinate=coordinate.slice(0,e.after_offset)+e.before+coordinate.slice(e.after_offset+e.after.length);}
   literal=after;for(const e of edit.complete_edits){N(literal.split(e.after).length===2,"unique whole source inline block inverse");literal=literal.replace(e.after,e.before);}
   N(coordinate===before&&literal===before,"entire actual source literal and coordinate inverse");
   bodyOffsets.push({name:fact.name,ordinal,original_source_offset:originalOffset,candidate_source_offset:newOffset,...edit});
  }
  const actual=validateBody("aggregate",fact.name,after,fact),m=newMetrics.get(fact.name);
  if(m)N(same(actual.body,m.body)&&actual.blocks===m.blocks&&actual.instructions===m.instructions&&same(actual.calls,m.calls),"actual aggregate facts match entire emitted unit facts");
  else N(same(actual,fact),"all original untouched whole facts preserved");
  N(actual.instructions===fact.instructions+10*(edit?edit.complete_edits.length:0)&&actual.blocks===fact.blocks&&same(actual.ABI,fact.ABI),"whole exact per-function metric delta and ABI preservation");
  afterFacts.push(actual);wholeBodyBindings.push({name:fact.name,ordinal,original_offset:originalOffset,candidate_offset:newOffset,before:fact.body,after:actual.body,edited:!!edit});
  inverseCoordinate.update(coordinate);inverseLiteral.update(literal);await emit(after);originalOffset+=before.length;newOffset+=after.length;ordinal++;
 }
 if(onEvent)await onEvent({stage:"aggregate_streamed",parent_part:i,complete_functions:ordinal,original_bytes:originalOffset,candidate_bytes:newOffset});
}
N(sourceBuffer===""&&ordinal===3908&&originalOffset===P.source.bytes&&newOffset===13712857,"all original and candidate complete source bytes through EOF");
if(outputBuffer){const r=await save("source/aggregate.part-"+parts.length+".hepta",outputBuffer,{kind:"aggregate-source",ordinal:parts.length,offset:partOffset});parts.push(r);partOffset+=outputBuffer.length;outputBuffer="";}
const parent=wholeOld.finish(),source=wholeNew.finish(),inv1=inverseCoordinate.finish(),inv2=inverseLiteral.finish();
N(same(parent,P.source)&&same(inv1,parent)&&same(inv2,parent)&&source.bytes===13712857&&partOffset===source.bytes,"entire actual parent SHA and both whole-source inverse SHA values");
for(const s of F.support){const q=supportRaws[s.name].parsed;for(const f of s.definitions){const actual=validateBody(s.name,f.name,q.definitions[f.name],f);N(same(actual,f),"every complete unchanged support fact rederived");}}
const graph=new Map(scopedNodes.map(n=>[n.scope+"::"+n.name,n.complete_callees])),done=new Set(),active=new Set(),topology=[];
for(const key of graph.keys()){if(done.has(key))continue;const stack=[[key,false]];while(stack.length){const[n,exit]=stack.pop();N(graph.has(n),"complete scoped DAG target");if(exit){active.delete(n);done.add(n);topology.push(n);continue;}if(done.has(n))continue;N(!active.has(n),"whole scoped source acyclic");active.add(n);stack.push([n,true]);for(const child of [...graph.get(n)].reverse())stack.push([child,false]);}}
N(done.size===3936&&scopedNodes.length===3936,"all3908+18+10 actual whole scoped definitions");
const newMap=new Map(afterFacts.map(r=>[r.name,r])),unitRoster=[],unitStorage=[],unitCalls=[],global=new Map(),deps={};
for(let i=0;i<P.unit_roster.length;i++){
 const old=P.unit_roster[i],up=unitUpdates.get(old.name),u=up?up.row:old;unitRoster.push(u);unitStorage.push(up?up.storage:P.unit_storage_receipts[i]);
 for(const name of u.exports){N(!global.has(name),"all exported definitions occur once");global.set(name,{unit:i,name:u.name,ABI:i===0||i===63?scopeFacts[u.name].get(name).ABI:newMap.get(name).ABI});}
 const local=new Set(u.complete_defined_function_order),facts=i===0||i===63?F.support.find(s=>s.name===u.name).definitions:u.complete_defined_function_order.map(n=>newMap.get(n));
 let all=0,external=0;const needed=new Set();for(const fact of facts)for(const[c,k]of fact.calls){all+=k;if(!local.has(c)){external+=k;needed.add(c);}}
 N(same(Array.from(needed).sort(lex),Object.keys(u.imports).sort(lex)),"complete exact emitted import declaration set");
 unitCalls.push({name:u.name,all_call_sites:all,predicted_external_call_sites:external});
}
for(let i=0;i<unitRoster.length;i++){const row=unitRoster[i],set=new Set();for(const[n,abi]of Object.entries(row.imports)){const provider=global.get(n);N(provider&&provider.unit<i&&same(provider.ABI,abi),"every actual module dependency forward with exact ABI");set.add(provider.name);}deps[row.name]=Array.from(set).sort(lex);}
const allCalls=unitCalls.reduce((n,x)=>n+x.all_call_sites,0),external=unitCalls.reduce((n,x)=>n+x.predicted_external_call_sites,0),blocks=afterFacts.reduce((n,x)=>n+x.blocks,0),instructions=afterFacts.reduce((n,x)=>n+x.instructions,0);
N(allCalls===43583&&external===31671&&external<32768&&blocks===42392&&instructions===189342&&global.size===3919&&unitRoster.length===64,"entire actual call capacity, metrics, exports and object count");
const manifest={...P.manifest,name:"main3908-dptr-inline-v1",runtime:{...P.manifest.runtime,sha256:source.sha256,functions:3908,blocks,instructions},units:unitRoster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))},manifestRaw=json(manifest);
const transformedFacts={...F,source,core:afterFacts,aggregate:{functions:3908,blocks,instructions},source_transformation:{kind:"exact_single_block_dptr_inline_using_unchanged_existing_local_getw_forwarders",parent,original_functions:3908,original_ABIs_preserved:true,unchanged_original_bodies:3266,changed_original_bodies:642,inline_call_sites:1061,additional_core_functions:0,additional_source_calls:0},native_executed:false,actual_ELF_relocation_rows_received:false};
const manifestFile=await save("manifest.json",manifestRaw,{kind:"manifest"}),factsFile=await save("facts.json",json(transformedFacts),{kind:"normalized-facts"});
const coreTopology=topology.filter(n=>n.startsWith("aggregate::")).map(n=>n.slice(11));
const prediction={all_calls:allCalls,external_calls:external,original_strict_threshold:32768,original_global_prediction_accepted:true,actual_ELF_relocation_rows_received:false};
const plan={...P,source,parent_source:parent,manifest,manifest_raw:manifestRaw,manifest_identity:U.identity(manifestRaw),unit_roster:unitRoster,unit_storage_receipts:unitStorage,complete_unit_call_metrics:unitCalls,total_call_sites:allCalls,predicted_external_call_sites:external,complete_import_declarations_checked:unitRoster.reduce((n,r)=>n+Object.keys(r.imports).length,0),module_dependencies:deps,profile:manifest.name,complete_grouping:{...P.complete_grouping,complete_config:{...P.complete_grouping.complete_config,source,profile:manifest.name},whole_original_topological_function_order:coreTopology},whole_original_topological_function_order:coreTopology,source_call_prediction:prediction,native_linker_requirement:{...P.native_linker_requirement,qualification:"HOLD",actual_binary_identity:null,actual_full_native_receipt_required:true,reason:"This distinct inline source requires fresh compiler/linker, unchanged ELF/stack gates and the original48x2 same-image behavior. Parent images and performance qualification do not transfer."},native_executed:false,actual_ELF_relocation_rows_received:false,qualification:"HOLD"};
const planFile=await save("complete-plan.json",json(plan),{kind:"complete-plan"});
const model={schema:"heptatorch.main3908.dptr-inline.complete-model.v1",status:"PASS_SOURCE_ONLY",parent_source:parent,candidate_source:source,complete_fixed_inputs:input,complete_dptr_source:expectedTemplate,complete_unit_bindings:unitReports,complete_body_edits:bodyOffsets,whole_body_bindings:wholeBodyBindings,whole_inverse_identities:{parent,coordinate:inv1,literal:inv2},unchanged_packing_limits:P.unchanged_original_packing_limits,unchanged_hard_limits:P.unchanged_original_builder_limits,complete_scoped_DAG_nodes:scopedNodes,complete_scoped_topological_order:topology,source_call_prediction:prediction,unchanged_original_functions:3266,changed_original_functions:642,inline_sites:1061,private_core_definitions_added:0,duplicate_core_definitions_added:0,new_core_functions:0,new_objects:0,all_original_ABIs_preserved:3908,existing_getw_forwarders_changed:false,Owner_source:F.support.find(s=>s.name==="owners").source,RNG_source:F.support.find(s=>s.name==="rng03").source,complete_received_inputs:received,source_stream_buffer_bytes:3000000,whole_parent_or_candidate_string_cached:false,actual_Python_executed:false,actual_native_executed:false,actual_ELF_or_stack_verified:false,actual_original48x2_behavior_verified:false,actual_performance_measured:false,qualification:"HOLD"};
const modelFile=await save("model.json",json(model),{kind:"complete-model"});
const index={schema:"heptatorch.main3908.dptr-inline.source-index.v1",status:"PASS_SOURCE_ONLY",parent_source:parent,source,functions:3908,units:64,source_parts:parts.map(p=>({path:p.path,blob_sha:p.blob,bytes:p.bytes,sha256:p.sha256,kind:p.kind,ordinal:p.ordinal,offset:p.offset})),complete_facts:factsFile,complete_plan:planFile,complete_model:modelFile,manifest:manifestFile,whole_original_support_units_unchanged:true,existing_forwarders_unchanged:24,changed_original_functions:642,inline_call_sites:1061,source_call_prediction:prediction,original_builder_changed:false,actual_native_image:null,qualification:"HOLD"};
const indexFile=await save("source-index.json",json(index),{kind:"source-index"});
return{schema:"heptatorch.main3908.dptr-inline.complete-streamed-emission.v1",status:"PASS_SOURCE_ONLY",source,parent,index:indexFile,files,complete_unit_storage:unitStorage,summary:{core_functions:3908,scoped_functions:3936,units:64,global_exports:3919,changed_functions:642,unchanged_functions:3266,inline_sites:1061,all_calls:43583,external_calls:31671,strict_margin:1096,blocks,instructions,maximum_SSA_slot:Math.max(...scopedNodes.map(x=>x.highest_ssa_slot)),whole_source_inverse_modes:2},complete_received_inputs:received,actual_Python_executed:false,actual_native_executed:false,qualification:"HOLD"};
}