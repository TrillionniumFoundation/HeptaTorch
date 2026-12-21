"use strict";
function createF64MseScalarView44SuccessorImage(U,T) {
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 const parentCore=4005,parentNative=4033,parentExports=4016;
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.blob_sha||a.blob_sha===b.blob_sha);
 function compose(C,P,K,records,probeRaw,destinations,capture) {
  if(typeof capture!=="function")throw Error("complete per-output capture required");
  const checks=[],check=(v,m)=>{if(!v)throw Error("verified4005 scalar-view44 SOURCE successor: "+m);checks.push(m);};
  check(records.length===64&&C.complete_units.length===64,"complete64 fixed parent units");
  check(K.schema==="heptatorch.f64-opcode17-kind44.placement-component.v1"&&K.status==="SOURCE_CANDIDATE_NATIVE_AND_COMPLETE_IMAGE_PENDING"&&K.source_only===true&&K.native_execution===false&&K.actual_CPython===false&&K.actual_Torch===false,"exact SOURCE-only inline view44 with explicit whole-body placement");
  check(Array.isArray(K.replacements)&&encode(K.replacements.map(r=>r.name))===encode(["view"])&&Array.isArray(K.additions)&&K.additions.length===0&&Array.isArray(K.moves)&&K.moves.length===1&&K.moves[0].name==="tosgd_try_previous_drop"&&K.moves[0].from_unit==="main_callforward_3908_v1_50"&&K.moves[0].to_unit==="main_callforward_3908_v1_51","exact one view replacement and one unchanged exported-body move with no additions");
  check(K.scope.opcode===17&&K.scope.dtype===4&&encode(K.scope.ranks)===encode([0,1,2,3,4])&&K.scope.preexisting_valid_and_contiguous_checks===true&&K.scope.cases46_47_unchanged===true&&K.scope.deterministic_inline===true,"fixed finite existing F64 view44 selected domain and unchanged case constructors");
  check(new Set(K.replacements.map(r=>r.name)).size===K.replacements.length&&new Set(K.additions.map(r=>r.name)).size===K.additions.length,"no repeated declared function changes");
  check(same(U.identity(encode(C)),{blob_sha:"e5677da5c4abe9898a10f1e7f991efa25e0a5744",bytes:112920,sha256:"32783d334f5c03d186c902e1858aaed27f8c0b7bcdf9fa99a2554b352f0bf8bc"})&&K.basis.published_scalar_source==="effa45fc8434b7552eea261d5bb4b6bccc38dcff","exact complete published parent4005 SOURCE contract");
  const restoredAuthored=JSON.parse(encode(K));restoredAuthored.schema=K.complete_authored_inverse.schema_before;restoredAuthored.moves=K.complete_authored_inverse.moves_before;
  check(encode(K.complete_authored_inverse.removed_keys)===encode(["authored_component","parent_source_contract","placement_boundary","complete_authored_inverse"]),"exact authored component inverse keys");
  for(const key of K.complete_authored_inverse.removed_keys)delete restoredAuthored[key];
  check(same(U.identity(encode(restoredAuthored)),K.authored_component)&&same(U.identity(encode(restoredAuthored)),{blob_sha:"e092e560ae71b3f69c3926116b01edfa9c4dbcd7",bytes:48869,sha256:"ce3c45cabfc5c679fa481c22aec7df6b70d3dba388771727682cada6a582d767"})&&same(U.identity(encode(C)),K.parent_source_contract),"complete original authored view component and exact parent contract remain bound");
  const replacements=K.replacements.length,added=K.additions.length,newCore=parentCore+added,newNative=parentNative+added,newExports=parentExports+added;
  const moveRows=K.moves===undefined?[]:K.moves,moved=new Map();
  check(Array.isArray(moveRows)&&new Set(moveRows.map(r=>r.name)).size===moveRows.length,"unique explicit whole-body moves");
  check(P.complete_counts.core_functions===parentCore&&P.complete_counts.native_definitions===parentNative&&P.complete_counts.global_exports===parentExports,"exact current4005 complete baseline plan");
  check(C.complete_counts.core_functions===parentCore&&C.complete_counts.native_definitions===parentNative&&C.complete_counts.global_exports===parentExports&&C.complete_counts.all_calls===45141&&C.complete_counts.external_calls===32455,"exact current4005 parent SOURCE population");
  const oldUnits=[],oldBodies={},oldRows={},oldCore=[],support=[];
  for(let i=0;i<records.length;i++){
   const q=records[i],pin=C.complete_units[i];
   check(q.name===pin.name&&same(U.identity(q.raw),pin),"whole exact parent unit "+pin.name);
   const parsed=T.parse(q.raw);
   const header=q.name==="rng03"?"tensor_rng_frozen03":q.name==="owners"?"tensor_generator_owners01":q.name;
   check(parsed.name===header,"exact original source module header "+q.name);
   parsed.program_header=parsed.name;parsed.name=q.name;
   const roster=P.unit_roster.find(r=>r.name===q.name);
   check(roster&&roster.metrics.signatures===parsed.rows.length&&roster.metrics.blocks===parsed.blocks&&roster.metrics.instructions===parsed.instructions,"complete original compiler population "+q.name);
   const definitions=parsed.rows.filter(r=>!r.external);
   check(encode(roster.definition_order)===encode(definitions.map(r=>r.name))&&encode(roster.exports)===encode(parsed.exports),"complete original definition and export order "+q.name);
   for(const r of definitions){
    const isSupport=q.name==="rng03"||q.name==="owners";
    if(isSupport)support.push(q.name+"/"+r.name);else oldCore.push(r.name);
    if(!isSupport||parsed.exports.includes(r.name)){
     check(!oldRows[r.name],"unique complete exported provider "+r.name);
     oldRows[r.name]={...r,unit:q.name};oldBodies[r.name]=q.raw.slice(r.offset,r.end);
    }
   }
   oldUnits.push(parsed);
  }
  check(oldCore.length===parentCore&&support.length===28,"all4005 core and28 support bodies");
  const target="mse_f64_v1_run",targetDeclarations=oldUnits.flatMap(p=>p.rows.filter(r=>r.name===target).map(r=>({unit:p.name,row:r}))),targetCallers=oldUnits.flatMap(p=>p.rows.filter(r=>!r.external&&r.calls.includes(target)).map(r=>({unit:p.name,row:r,occurrences:r.calls.filter(n=>n===target).length})));
  check(targetDeclarations.length===1&&targetDeclarations[0].unit==="main_callforward_3908_v1_49"&&!targetDeclarations[0].row.external,"all64 declarations bind exactly one local private implementation and no imported ABI");
  check(targetCallers.length===1&&targetCallers[0].unit==="main_callforward_3908_v1_49"&&targetCallers[0].row.name==="mse_f64_v1_backward"&&targetCallers[0].occurrences===1,"all64 complete caller census binds the one repaired local call");
  check(oldBodies.mse_f64_v1_backward.includes('call(run_s,run_trace,run_work,run_grads,run_marks,run_node,run_retain,run_expected) {"function":"mse_f64_v1_run"}')&&encode(oldRows.mse_f64_v1_run.ABI.parameters)===encode(["mutbuf","u64","u64","u64","u64","u64","u64","u64"]),"preserve the repaired single-mutbuf private run and one caller");
  for(const p of K.protected_functions){
   const source=records.find(q=>q.name===p.unit.name);
   check(source&&same(U.identity(source.raw),p.unit),"whole protected source unit "+p.name);
   check(source.raw.slice(p.range[0],p.range[1])&&same(U.identity(source.raw.slice(p.range[0],p.range[1])),p.body_identity),"complete exact protected source range "+p.name);
  }
  for(const [name,ABI] of Object.entries(K.direct_provider_headers))check(oldRows[name]&&encode(oldRows[name].ABI)===encode(ABI),"actual complete direct-callee provider ABI "+name);
  check(K.replacements[0].after===K.body_map.view&&K.replacements[0].after.endsWith(K.replacements[0].before.slice(K.replacements[0].before.indexOf("block b4("))),"complete original fallback suffix unchanged");
  const movedName=K.moves[0].name,rootOccurrences=[];
  for(const source of records)for(const text of source.raw.split("\n"))if(new RegExp("\\b"+movedName+"\\b").test(text))rootOccurrences.push({unit:source.name,text});
  check(rootOccurrences.length===2&&rootOccurrences.every(r=>r.unit==="main_callforward_3908_v1_50")&&rootOccurrences.filter(r=>r.text.startsWith("exports(")).length===1&&rootOccurrences.filter(r=>r.text.startsWith("fn "+movedName+"(")&&r.text.endsWith("entry(b0)")).length===1,"whole64 symbol/root audit has one exact exported entry and definition with no caller or hidden name reference");
  const parentGraph=T.graph(oldUnits);
  check(parentGraph.all_calls===C.complete_counts.all_calls&&parentGraph.external_calls===C.complete_counts.external_calls,"complete actual parent graph joined to contract");
  const bodies={...oldBodies},rows={...oldRows},changed=new Map(),additions=new Map();
  for(const r of K.replacements){
   check(oldBodies[r.name]===r.before&&same(U.identity(r.before),r.before_identity)&&same(U.identity(r.after),r.after_identity),"whole exact current replacement before and after "+r.name);
   let body=r.before;
   for(const e of r.edits){check(body.split(e.before).length===2,"unique forward edit "+r.name+"/"+e.label);body=body.replace(e.before,e.after);}
   check(body===r.after,"entire forward replacement "+r.name);
   for(const e of r.edits.slice().reverse()){check(body.split(e.after).length===2,"unique reverse edit "+r.name+"/"+e.label);body=body.replace(e.after,e.before);}
   check(body===r.before,"entire inverse replacement "+r.name);
   const p=T.parse("hia-asm.v1 hepta.hia.program.v8 component\n"+r.after,false);
   const declared={parameters:r.ABI.parameters,results:r.ABI.results,effects:r.ABI.effects.slice().sort()};
   check(p.rows.length===1&&p.rows[0].name===r.name&&encode(oldRows[r.name].ABI)===encode(declared)&&encode(p.rows[0].ABI)===encode(declared),"every original parsed canonical function ABI remains unchanged "+r.name);
   check(oldRows[r.name].unit===r.unit&&same(U.identity(records.find(q=>q.name===r.unit).raw),r.source_unit),"exact replacement bound to its complete original unit "+r.name);
   bodies[r.name]=r.after;rows[r.name]={...p.rows[0],unit:oldRows[r.name].unit};changed.set(r.name,r);
  }
  for(const r of K.additions){
   check(!oldRows[r.name]&&!additions.has(r.name)&&same(U.identity(r.body),r.identity),"new complete body and absent original name "+r.name);
   const p=T.parse("hia-asm.v1 hepta.hia.program.v8 component\n"+r.body,false);
   check(p.rows.length===1&&p.rows[0].name===r.name&&encode(p.rows[0].ABI)===encode(r.ABI),"complete new ABI "+r.name);
   check(P.original_physical_unit_order.includes(destinations[r.name])&&destinations[r.name]===r.unit&&destinations[r.name]!=="rng03"&&destinations[r.name]!=="owners","exact authored existing target unit "+r.name);
   bodies[r.name]=r.body;rows[r.name]={...p.rows[0],unit:destinations[r.name]};additions.set(r.name,r);
  }
  for(const r of moveRows){
   check(oldCore.includes(r.name)&&!changed.has(r.name)&&!additions.has(r.name),"only unchanged existing core bodies may move "+r.name);
   check(r.from_unit===oldRows[r.name].unit&&P.original_physical_unit_order.includes(r.to_unit)&&r.to_unit!=="rng03"&&r.to_unit!=="owners"&&r.from_unit!==r.to_unit,"exact existing source and destination units "+r.name);
   check(r.body===oldBodies[r.name]&&same(U.identity(r.body),r.identity)&&encode(r.ABI)===encode(oldRows[r.name].ABI),"entire moved body and original ABI unchanged "+r.name);
   rows[r.name]={...oldRows[r.name],unit:r.to_unit};moved.set(r.name,r);
  }
  check(Object.keys(destinations).length===added&&[...additions.keys()].every(n=>destinations[n]),"exact declared new placements");
  const callDelta=K.replacements.reduce((n,r)=>n+rows[r.name].calls.length-oldRows[r.name].calls.length,0)+K.additions.reduce((n,r)=>n+rows[r.name].calls.length,0);
  const currentUnits=[],unitResults=[],unitInverse=[],completeFunctionCorrespondence=[],currentRawByName={},actualCoreBodies={},ordinal=Object.fromEntries(records.map((r,i)=>[r.name,i]));
  for(let i=0;i<records.length;i++){
   const q=records[i],old=oldUnits[i],oldNames=old.rows.filter(r=>!r.external).map(r=>r.name);
   const extra=[...additions.keys()].filter(n=>destinations[n]===q.name);
   const outgoing=moveRows.filter(r=>r.from_unit===q.name).map(r=>r.name),incoming=moveRows.filter(r=>r.to_unit===q.name).map(r=>r.name);
   let names=[...oldNames.filter(n=>!outgoing.includes(n)),...extra,...incoming];
   const expectedExports=[...old.exports.filter(n=>!outgoing.includes(n)),...extra,...incoming];
   const affected=extra.length>0||outgoing.length>0||incoming.length>0||oldNames.some(n=>changed.has(n));
   const isSupport=q.name==="rng03"||q.name==="owners";
   check(!isSupport||!affected,"both complete original support units unchanged "+q.name);
   let raw=q.raw;
   if(affected){
    const localNames=new Set(names),visiting=new Set(),finished=new Set(),ordered=[];
    function visitLocal(name){
     if(finished.has(name))return;
     check(!visiting.has(name),"acyclic complete local function dependencies "+q.name+"/"+name);
     visiting.add(name);
     for(const dependency of rows[name].calls)if(localNames.has(dependency))visitLocal(dependency);
     visiting.delete(name);finished.add(name);ordered.push(name);
    }
    for(const name of names)visitLocal(name);
    check(ordered.length===names.length&&new Set(ordered).size===names.length,"complete deterministic local definition population "+q.name);
    names=ordered;
    const local=new Set(names),imports=[...new Set(names.flatMap(n=>rows[n].calls).filter(n=>!local.has(n)))].sort();
    for(const name of imports){check(rows[name]&&ordinal[rows[name].unit]<i,"actual earlier imported complete provider "+q.name+"/"+name);}
    raw=q.raw.slice(0,q.raw.indexOf("\n")+1)+"exports("+expectedExports.join(",")+")\n"
      +imports.map(n=>rows[n].header.replace(/entry\([^)]*\)\n$/,"external()\n")).join("")
      +names.map(n=>bodies[n]).join("");
   }
   const p=affected?T.parse(raw):old;
   if(affected){check(p.name===old.program_header,"new exact module header "+q.name);p.program_header=p.name;p.name=q.name;}
   const actual=p.rows.filter(r=>!r.external);
   check(encode(actual.map(r=>r.name))===encode(names),"all actual definitions follow deterministic dependency-first order with exact body homes "+q.name);
   check(encode(p.exports)===encode(expectedExports),"all original exports preserved globally and exact per-unit moves "+q.name);
   if(affected){
    const position=Object.fromEntries(actual.map((r,j)=>[r.name,j]));
    for(const r of actual)for(const dependency of r.calls)if(position[dependency]!==undefined)check(position[dependency]<position[r.name],"complete earlier local provider "+q.name+"/"+r.name+"/"+dependency);
   }
   for(const r of actual){
    const body=raw.slice(r.offset,r.end);
    const originalRow=old.rows.find(x=>!x.external&&x.name===r.name);
    const expectedRow=isSupport?originalRow:rows[r.name];
    const expectedBody=isSupport?q.raw.slice(originalRow.offset,originalRow.end):bodies[r.name];
    check(body===expectedBody&&same(U.identity(body),expectedRow.identity),"every complete actual body "+q.name+"/"+r.name);
    check(encode(r.ABI)===encode(expectedRow.ABI),"every complete actual ABI "+q.name+"/"+r.name);
    if(!isSupport){check(!actualCoreBodies[r.name],"one actual successor definition "+r.name);actualCoreBodies[r.name]={body,unit:q.name,identity:r.identity};}
    const originalGlobal=isSupport?originalRow:oldRows[r.name];
    completeFunctionCorrespondence.push({name:r.name,unit:q.name,before_unit:originalGlobal?(isSupport?q.name:originalGlobal.unit):null,before:originalGlobal?.identity??null,after:r.identity,before_ABI:originalGlobal?.ABI??null,ABI:r.ABI,placement:additions.has(r.name)?"NEW_EXPLICIT_PLACEMENT":moved.has(r.name)?"EXACT_DECLARED_WHOLE_BODY_MOVE":"ORIGINAL_UNIT",classification:additions.has(r.name)?"ADDED":changed.has(r.name)?"EXACT_REVERSIBLE_REPLACEMENT":"WHOLE_UNCHANGED"});
   }
   currentRawByName[q.name]=raw;
   const out={name:q.name,pin:U.identity(raw),before:U.identity(q.raw),whole_unchanged:raw===q.raw,definitions:actual.length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,all_calls:p.calls,external_calls:p.external_calls,exports:p.exports,complete_defined_function_order:names,complete_import_order:p.rows.filter(r=>r.external).map(r=>r.name)};
   capture("unit:"+q.name,raw);currentUnits.push(p);unitResults.push(out);
   // Whole unit inverse follows after every exact moved body is present.
  }
  for(let i=0;i<records.length;i++){
   const q=records[i],old=oldUnits[i],next=currentUnits[i],actualRaw=currentRawByName[q.name],oldNames=old.rows.filter(r=>!r.external).map(r=>r.name),out=unitResults[i],isSupport=q.name==="rng03"||q.name==="owners";
   let restored=q.raw.slice(0,old.first_body_offset);
   for(const n of oldNames){
    const actual=isSupport?next.rows.find(r=>!r.external&&r.name===n):actualCoreBodies[n];
    check(!!actual,"every original body has a whole actual successor location "+q.name+"/"+n);
    let body=isSupport?actualRaw.slice(actual.offset,actual.end):actual.body;
    const replacement=changed.get(n);
    if(replacement)for(const e of replacement.edits.slice().reverse()){check(body.split(e.after).length===2,"whole actual unit inverse literal "+q.name+"/"+n+"/"+e.label);body=body.replace(e.after,e.before);}
    restored+=body;
   }
   check(restored===q.raw,"entire original unit recovered from complete actual successor bodies "+q.name);
   unitInverse.push({name:q.name,before:out.before,after:out.pin,complete_original_envelope:q.raw.slice(0,old.first_body_offset),complete_old_definition_order:oldNames,complete_new_definition_order:out.complete_defined_function_order,removed_added_definitions:[...additions.keys()].filter(n=>destinations[n]===q.name),incoming_unchanged_moves:moveRows.filter(r=>r.to_unit===q.name),outgoing_unchanged_moves:moveRows.filter(r=>r.from_unit===q.name),complete_reverse_replacements:oldNames.filter(n=>changed.has(n)),entire_parent_reconstructed:true});
  }
  for(const r of moveRows)check(actualCoreBodies[r.name].unit===r.to_unit&&actualCoreBodies[r.name].body===r.body,"whole moved definition observed at its exact new location "+r.name);
  check(encode(unitResults.filter(r=>!r.whole_unchanged).map(r=>r.name))===encode(["main_callforward_3908_v1_50","main_callforward_3908_v1_51"]),"only complete unit50 and whole-body destination51 changed;62 parent units are identical");
  for(const p of K.protected_functions){
   const unit=currentUnits.find(q=>q.name===p.unit.name),row=unit.rows.find(r=>r.name===p.name);
   check(row&&same(U.identity(row.external?row.header:currentRawByName[p.unit.name].slice(row.offset,row.end)),p.body_identity),"complete protected declaration or definition retained "+p.name);
  }
  const before50=oldUnits.find(q=>q.name==="main_callforward_3908_v1_50"),after50=currentUnits.find(q=>q.name==="main_callforward_3908_v1_50");
  const oldImports=before50.rows.filter(r=>r.external).map(r=>r.name),newImports=after50.rows.filter(r=>r.external).map(r=>r.name);
  check(encode(newImports.filter(n=>!oldImports.includes(n)))===encode(["bind_alias","f64permview_valid_v1"])&&oldImports.every(n=>newImports.includes(n)),"exact two new complete imported provider declarations and all original imports retained");
  const main=T.graph(currentUnits);
  const originalProbe=T.parse(probeRaw);
  check(originalProbe.name==="tensor_generator_owners01"&&same(U.identity(probeRaw),C.owners_probe_storage),"entire unchanged qualification Owner probe");
  originalProbe.program_header=originalProbe.name;originalProbe.name="owners";
  const probeUnits=currentUnits.map(r=>r.name==="owners"?originalProbe:r),probe=T.graph(probeUnits);
  check(main.complete_core_definitions.length===newCore&&probe.complete_core_definitions.length===newCore,"complete main and probe successor core definitions");
  check(main.complete_units.reduce((n,r)=>n+r.functions,0)===newNative,"complete successor native definitions");
  check(currentUnits.reduce((n,r)=>n+r.exports.length,0)===newExports,"all unchanged and declared-added exports");
  check(encode(oldUnits.flatMap(r=>r.exports).sort())===encode(currentUnits.flatMap(r=>r.exports).sort()),"complete original exported symbol population survives the one exact placement move");
  check(main.all_calls===parentGraph.all_calls+callDelta,"all actual call sites equal exact whole-body delta");
  check(probe.all_calls-main.all_calls===8&&probe.external_calls-main.external_calls===7,"exact original qualification probe extra-call population");
  check(main.external_calls<32768&&probe.external_calls<32768,"both original strict external-call bounds");
  for(const p of probeUnits)check(p.identity.bytes<=1048576&&p.rows.length<=256&&p.rows.filter(r=>!r.external).length<=256&&p.blocks<=2560&&p.instructions<=8192&&p.rows.filter(r=>!r.external).every(r=>r.blocks<=256),"all original actual SOURCE compiler bounds including probe "+p.name);
  const oldOrder=P.whole_current_aggregate_definition_order;
  check(oldOrder.length===parentCore&&new Set(oldOrder).size===parentCore&&oldOrder.every(n=>oldCore.includes(n)),"complete original4005 aggregate order");
  const prefix="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
  const oldAggregate=prefix+oldOrder.map(n=>oldBodies[n]).join("");
  check(same(U.identity(oldAggregate),C.source),"entire4005 aggregate reconstructed from actual original units");
  const order=[...oldOrder,...additions.keys()],aggregate=prefix+order.map(n=>bodies[n]).join("");
  const completeCore=new Set(order),globalVisiting=new Set(),globalFinished=new Set(),topological=[];
  function visitCore(name){
   if(globalFinished.has(name))return;
   check(!globalVisiting.has(name),"complete acyclic core function graph "+name);
   globalVisiting.add(name);
   for(const dependency of rows[name].calls)if(completeCore.has(dependency))visitCore(dependency);
   globalVisiting.delete(name);globalFinished.add(name);topological.push(name);
  }
  for(const name of order)visitCore(name);
  check(topological.length===newCore&&new Set(topological).size===newCore,"entire deterministic topological function population");
  const a=T.parse(aggregate,false);
  check(a.rows.length===newCore&&a.calls===main.all_calls-105,"entire successor aggregate and original support105-call relation");
  const restoredAggregate=prefix+oldOrder.map(n=>{
   let body=aggregate.slice(a.rows.find(r=>r.name===n).offset,a.rows.find(r=>r.name===n).end);
   if(changed.has(n))for(const e of changed.get(n).edits.slice().reverse())body=body.replace(e.after,e.before);
   return body;
  }).join("");
  check(restoredAggregate===oldAggregate,"entire actual aggregate inverse back to4005");
  const classes=Object.fromEntries(["WHOLE_UNCHANGED","EXACT_REVERSIBLE_REPLACEMENT","ADDED"].map(kind=>[kind,completeFunctionCorrespondence.filter(r=>r.classification===kind).length]));
  check(classes.WHOLE_UNCHANGED===parentNative-replacements&&classes.EXACT_REVERSIBLE_REPLACEMENT===replacements&&classes.ADDED===added,"entire exact unchanged/replaced/added function partition");
  capture("complete-main-graph",main);capture("complete-probe-graph",probe);
  capture("complete-aggregate",aggregate);
  capture("complete-unit-inverse",unitInverse);
  capture("complete-function-correspondence",completeFunctionCorrespondence);
  const result={schema:"heptatorch.current4005.scalar-view44-successor-source-composition.v1",status:"PASS_COMPLETE_SUCCESSOR_SOURCE_IMAGE",checks:checks.length,complete_checks:checks,
    parent_source:C.source,source:U.identity(aggregate),parent_source_contract:U.identity(encode(C)),component:U.identity(encode(K)),
    core_functions:newCore,native_definitions:newNative,global_exports:newExports,objects:64,
    parent_core_functions:parentCore,parent_native_definitions:parentNative,exact_call_delta:callDelta,
    main:{all_calls:main.all_calls,external_calls:main.external_calls,complete_graph:U.identity(encode(main))},
    probe:{all_calls:probe.all_calls,external_calls:probe.external_calls,complete_graph:U.identity(encode(probe)),unchanged_owner_probe:U.identity(probeRaw)},
    complete_units:unitResults,whole_unchanged_units:unitResults.filter(r=>r.whole_unchanged).length,
    changed_units:unitResults.filter(r=>!r.whole_unchanged).map(r=>r.name),old_function_moves:moveRows.length,complete_function_moves:moveRows,new_placements:destinations,
    complete_function_correspondence:U.identity(encode(completeFunctionCorrespondence)),function_classes:classes,
    complete_unit_inverse:U.identity(encode(unitInverse)),complete_parent_aggregate_inverse:true,
    complete_aggregate_definition_order:order,complete_topological_function_order:topological,affected_local_definitions_dependency_first:true,original_all_source_and_compiler_caps_preserved:true,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,actual_ELF_and_stack_qualified:false,formal_acceptance_increment:0};
  capture("complete-original-result",result);
  return result;
 }
 return Object.freeze({compose});
}
