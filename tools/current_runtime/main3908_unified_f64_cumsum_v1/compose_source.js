"use strict";
function createTrackedF64CumsumImage99(U,T) {
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.blob_sha||a.blob_sha===b.blob_sha);
 function compose(C,P,K,records,probeRaw,destinations,capture) {
  if(typeof capture!=="function")throw Error("complete per-output capture required");
  const checks=[],check=(v,m)=>{if(!v)throw Error("tracked F64 cumsum image: "+m);checks.push(m);};
  check(records.length===64&&C.complete_units.length===64,"complete64 fixed parent units");
  check(K.replacements.length===6&&K.additions.length===3&&K.source_only===true,"fixed six replacements and three new functions");
  check(P.complete_function_count===3960&&P.total_native_defined_functions===3988,"complete current3960 baseline plan");
  const oldUnits=[],oldBodies={},oldRows={},oldCore=[],support=[];
  for(let i=0;i<records.length;i++){
   const q=records[i],pin=C.complete_units[i];
   check(q.name===pin.name&&same(U.identity(q.raw),pin),"whole exact parent unit "+pin.name);
   const parsed=T.parse(q.raw);
   const header=q.name==="rng03"?"tensor_rng_frozen03":q.name==="owners"?"tensor_generator_owners01":q.name;
   check(parsed.name===header,"exact original source module header "+q.name);
   parsed.program_header=parsed.name;parsed.name=q.name;
   const roster=P.unit_roster.find(r=>r.name===q.name);
   check(roster&&roster.signatures===parsed.rows.length&&roster.blocks===parsed.blocks&&roster.instructions===parsed.instructions,"complete original compiler population "+q.name);
   const definitions=parsed.rows.filter(r=>!r.external);
   check(encode(roster.complete_defined_function_order)===encode(definitions.map(r=>r.name))&&encode(roster.exports)===encode(parsed.exports),"complete original definition and export order "+q.name);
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
  check(oldCore.length===3960&&support.length===28,"all3960 core and28 support bodies");
  const parentGraph=T.graph(oldUnits);
  check(parentGraph.all_calls===C.complete_counts.all_calls&&parentGraph.external_calls===C.complete_counts.external_calls,"complete actual parent graph joined to contract");
  const bodies={...oldBodies},rows={...oldRows},changed=new Map(),additions=new Map();
  for(const r of K.replacements){
   check(oldBodies[r.name]===r.complete_before&&same(U.identity(r.complete_before),r.before_identity)&&same(U.identity(r.complete_after),r.after_identity),"whole exact current replacement before and after "+r.name);
   let body=r.complete_before;
   for(const e of r.edits){check(body.split(e.before).length===2,"unique forward edit "+r.name+"/"+e.label);body=body.replace(e.before,e.after);}
   check(body===r.complete_after,"entire forward replacement "+r.name);
   for(const e of r.edits.slice().reverse()){check(body.split(e.after).length===2,"unique reverse edit "+r.name+"/"+e.label);body=body.replace(e.after,e.before);}
   check(body===r.complete_before,"entire inverse replacement "+r.name);
   const p=T.parse("hia-asm.v1 hepta.hia.program.v8 component\n"+r.complete_after,false);
   check(p.rows.length===1&&p.rows[0].name===r.name&&encode(p.rows[0].ABI)===encode(oldRows[r.name].ABI)&&encode(p.rows[0].ABI)===encode(r.ABI),"complete original ABI preserved "+r.name);
   bodies[r.name]=r.complete_after;rows[r.name]={...p.rows[0],unit:oldRows[r.name].unit};changed.set(r.name,r);
  }
  for(const r of K.additions){
   check(!oldRows[r.name]&&!additions.has(r.name)&&same(U.identity(r.complete_body),r.identity),"new complete body and absent original name "+r.name);
   const p=T.parse("hia-asm.v1 hepta.hia.program.v8 component\n"+r.complete_body,false);
   check(p.rows.length===1&&p.rows[0].name===r.name&&encode(p.rows[0].ABI)===encode(r.ABI),"complete new ABI "+r.name);
   check(P.fixed_core_unit_order.includes(destinations[r.name]),"existing fixed target unit "+r.name);
   bodies[r.name]=r.complete_body;rows[r.name]={...p.rows[0],unit:destinations[r.name]};additions.set(r.name,r);
  }
  check(Object.keys(destinations).length===3&&[...additions.keys()].every(n=>destinations[n]),"exact three explicit new placements");
  const currentUnits=[],unitResults=[],unitInverse=[],completeFunctionCorrespondence=[],ordinal=Object.fromEntries(records.map((r,i)=>[r.name,i]));
  for(let i=0;i<records.length;i++){
   const q=records[i],old=oldUnits[i],oldNames=old.rows.filter(r=>!r.external).map(r=>r.name);
   const extra=[...additions.keys()].filter(n=>destinations[n]===q.name),names=[...oldNames,...extra];
   const affected=extra.length>0||oldNames.some(n=>changed.has(n));
   const isSupport=q.name==="rng03"||q.name==="owners";
   check(!isSupport||!affected,"both complete original support units unchanged "+q.name);
   let raw=q.raw;
   if(affected){
    const local=new Set(names),imports=[...new Set(names.flatMap(n=>rows[n].calls).filter(n=>!local.has(n)))].sort();
    for(const name of imports){check(rows[name]&&ordinal[rows[name].unit]<i,"actual earlier imported complete provider "+q.name+"/"+name);}
    raw=q.raw.slice(0,q.raw.indexOf("\n")+1)+"exports("+[...old.exports,...extra].join(",")+")\n"
      +imports.map(n=>rows[n].header.replace(/entry\([^)]*\)\n$/,"external()\n")).join("")
      +names.map(n=>bodies[n]).join("");
   }
   const p=affected?T.parse(raw):old;
   if(affected){check(p.name===old.program_header,"new exact module header "+q.name);p.program_header=p.name;p.name=q.name;}
   const actual=p.rows.filter(r=>!r.external);
   check(encode(actual.map(r=>r.name))===encode(names),"no old function relocation; exact new definition order "+q.name);
   check(encode(p.exports)===encode([...old.exports,...extra]),"all old exports unchanged and new exports exact "+q.name);
   for(const r of actual){
    const body=raw.slice(r.offset,r.end);
    const originalRow=old.rows.find(x=>!x.external&&x.name===r.name);
    const expectedRow=isSupport?originalRow:rows[r.name];
    const expectedBody=isSupport?q.raw.slice(originalRow.offset,originalRow.end):bodies[r.name];
    check(body===expectedBody&&same(U.identity(body),expectedRow.identity),"every complete actual body "+q.name+"/"+r.name);
    check(encode(r.ABI)===encode(expectedRow.ABI),"every complete actual ABI "+q.name+"/"+r.name);
    completeFunctionCorrespondence.push({name:r.name,unit:q.name,before:originalRow?.identity??null,after:r.identity,ABI:r.ABI,classification:additions.has(r.name)?"ADDED":changed.has(r.name)?"EXACT_REVERSIBLE_REPLACEMENT":"WHOLE_UNCHANGED"});
   }
   let restored=q.raw.slice(0,old.first_body_offset);
   for(const n of oldNames){
    let body=raw.slice(actual.find(r=>r.name===n).offset,actual.find(r=>r.name===n).end);
    const replacement=changed.get(n);
    if(replacement)for(const e of replacement.edits.slice().reverse()){check(body.split(e.after).length===2,"whole actual unit inverse literal "+q.name+"/"+n+"/"+e.label);body=body.replace(e.after,e.before);}
    restored+=body;
   }
   check(restored===q.raw,"entire original unit reconstructed from actual successor "+q.name);
   const out={name:q.name,pin:U.identity(raw),before:U.identity(q.raw),whole_unchanged:raw===q.raw,definitions:actual.length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,all_calls:p.calls,external_calls:p.external_calls,exports:p.exports,complete_defined_function_order:names,complete_import_order:p.rows.filter(r=>r.external).map(r=>r.name)};
   capture("unit:"+q.name,raw);currentUnits.push(p);unitResults.push(out);
   unitInverse.push({name:q.name,before:out.before,after:out.pin,complete_original_envelope:q.raw.slice(0,old.first_body_offset),complete_old_definition_order:oldNames,complete_new_definition_order:names,removed_new_definitions:extra,complete_reverse_replacements:oldNames.filter(n=>changed.has(n)),entire_parent_reconstructed:true});
  }
  const main=T.graph(currentUnits);
  const originalProbe=T.parse(probeRaw);
  check(originalProbe.name==="tensor_generator_owners01"&&same(U.identity(probeRaw),C.owners_probe_storage),"entire unchanged qualification Owner probe");
  originalProbe.program_header=originalProbe.name;originalProbe.name="owners";
  const probeUnits=currentUnits.map(r=>r.name==="owners"?originalProbe:r),probe=T.graph(probeUnits);
  check(main.complete_core_definitions.length===3963&&probe.complete_core_definitions.length===3963,"complete main and probe3963 core definitions");
  check(main.complete_units.reduce((n,r)=>n+r.functions,0)===3991,"complete main3991 native definitions");
  check(currentUnits.reduce((n,r)=>n+r.exports.length,0)===3974,"complete3974 unchanged-plus-three exports");
  check(main.all_calls===44405+124,"all124 actual added call sites");
  check(probe.all_calls-main.all_calls===8&&probe.external_calls-main.external_calls===7,"exact original qualification probe extra-call population");
  check(main.external_calls<32768&&probe.external_calls<32768,"both original strict external-call bounds");
  for(const p of probeUnits)check(p.identity.bytes<=1048576&&p.rows.length<=256&&p.rows.filter(r=>!r.external).length<=256&&p.blocks<=2560&&p.instructions<=8192&&p.rows.filter(r=>!r.external).every(r=>r.blocks<=256),"all original actual SOURCE compiler bounds including probe "+p.name);
  const oldOrder=P.whole_current_aggregate_definition_order;
  check(oldOrder.length===3960&&new Set(oldOrder).size===3960&&oldOrder.every(n=>oldCore.includes(n)),"complete original aggregate order");
  const prefix="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
  const oldAggregate=prefix+oldOrder.map(n=>oldBodies[n]).join("");
  check(same(U.identity(oldAggregate),C.source),"entire3960 aggregate reconstructed from actual original units");
  const order=[...oldOrder,...additions.keys()],aggregate=prefix+order.map(n=>bodies[n]).join("");
  const a=T.parse(aggregate,false);
  check(a.rows.length===3963&&a.calls===main.all_calls-105,"entire3963 aggregate and original support105-call relation");
  const restoredAggregate=prefix+oldOrder.map(n=>{
   let body=aggregate.slice(a.rows.find(r=>r.name===n).offset,a.rows.find(r=>r.name===n).end);
   if(changed.has(n))for(const e of changed.get(n).edits.slice().reverse())body=body.replace(e.after,e.before);
   return body;
  }).join("");
  check(restoredAggregate===oldAggregate,"entire actual aggregate inverse back to3960");
  const classes=Object.fromEntries(["WHOLE_UNCHANGED","EXACT_REVERSIBLE_REPLACEMENT","ADDED"].map(kind=>[kind,completeFunctionCorrespondence.filter(r=>r.classification===kind).length]));
  check(classes.WHOLE_UNCHANGED===3982&&classes.EXACT_REVERSIBLE_REPLACEMENT===6&&classes.ADDED===3,"whole native function correspondence3982 unchanged6 replacement3 additions");
  capture("complete-main-graph",main);capture("complete-probe-graph",probe);
  capture("complete-aggregate",aggregate);
  capture("complete-unit-inverse",unitInverse);
  capture("complete-function-correspondence",completeFunctionCorrespondence);
  const result={schema:"heptatorch.tracked-f64-cumsum.complete-image-source-composition.v1",status:"PASS_COMPLETE_3963_SOURCE_IMAGE",checks:checks.length,complete_checks:checks,
    parent_source:C.source,source:U.identity(aggregate),parent_source_contract:U.identity(encode(C)),component:U.identity(encode(K)),
    core_functions:3963,native_definitions:3991,global_exports:3974,objects:64,
    main:{all_calls:main.all_calls,external_calls:main.external_calls,complete_graph:U.identity(encode(main))},
    probe:{all_calls:probe.all_calls,external_calls:probe.external_calls,complete_graph:U.identity(encode(probe)),unchanged_owner_probe:U.identity(probeRaw)},
    complete_units:unitResults,whole_unchanged_units:unitResults.filter(r=>r.whole_unchanged).length,
    changed_units:unitResults.filter(r=>!r.whole_unchanged).map(r=>r.name),old_function_moves:0,new_placements:destinations,
    complete_function_correspondence:U.identity(encode(completeFunctionCorrespondence)),function_classes:classes,
    complete_unit_inverse:U.identity(encode(unitInverse)),complete_parent_aggregate_inverse:true,
    complete_aggregate_definition_order:order,original_all_source_and_compiler_caps_preserved:true,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,actual_ELF_and_stack_qualified:false,formal_acceptance_increment:0};
  capture("complete-original-result",result);
  return result;
 }
 return Object.freeze({compose});
}
