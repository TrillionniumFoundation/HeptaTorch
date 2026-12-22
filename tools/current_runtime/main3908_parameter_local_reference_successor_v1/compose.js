"use strict";
function createParameterReplyCompleteSuccessor(U,T) {
 const encode=x=>JSON.stringify(x,null,2)+"\n",cp=x=>JSON.parse(JSON.stringify(x));
 const pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function compose(I,read,capture) {
  const checks=[],check=(ok,label)=>{if(!ok)throw Error("Parameter reply SOURCE: "+label);checks.push(label);};
  check(I.schema==="heptatorch.parameter-reply-composition-input.v1"&&typeof read==="function"&&typeof capture==="function","fixed input and complete capture callbacks");
  const inputs=[];
  function take(p,role){const raw=read(p);check(typeof raw==="string"&&same(U.identity(raw),p),"entire physical "+role);inputs.push({role,pin:p});return raw;}
  const sraw=take(I.source,"parent SOURCE"),kraw=take(I.placement,"parent cumulative placement"),araw=take(I.authored_component,"whole authored Parameter local-reference component"),probeRaw=take(I.owner_probe,"original whole Owner probe");
  const C=JSON.parse(sraw),K=JSON.parse(kraw),Author=JSON.parse(araw);
  const A={...Author,moves:Author.complete_moves,complete_replacements:Author.complete_replacements.map(r=>({...r,placement:r.source,before:{...r.before_identity,...r.range},after:r.after_identity,abi:r.complete_before.split("\n")[0],unique_literal_edits:r.edits}))};
  check(same(U.identity(sraw),{blob_sha:"6eeb4d48418cc5d1043a6f42c3395ca855c606aa",bytes:195459,sha256:"d4d4dfc4c0d78f568d778e379da287911dccf8f7732a16a5b84cdb3bbf3cac9d"}),"exact R5 canonical SOURCE");
  check(I.source_publication_commit==="c52e2e1a55dc26df7d2c602d773eb749d81df249","real detached R5 SOURCE publication");
  check(C.source.bytes===C.complete_source_identity.bytes&&C.source.sha256===C.complete_source_identity.sha256&&typeof C.complete_source_identity.blob_sha==="string","legacy two-field source and complete three-field identity agree");
  check(same(U.identity(kraw),C.canonical_component)&&same(U.identity(araw),{blob_sha:"82fe9a9b7ca8ed533cf91e733671b96919ae8add",bytes:7286,sha256:"d4ad20462b578cd3b4dacc8e2b5b344b47eefffa9e850be1711dc986b21484b1"}),"fixed parent placement and final one-function author");
  const pm=JSON.parse(take(I.plan_manifest,"parent complete physical plan manifest"));
  check(pm.schema==="heptatorch.mse4005.scalar-view44-complete-physical-parts.v1"&&pm.encoding==="UTF-8"&&pm.logical_aggregate_GET_permitted===false&&pm.logical_aggregate_blob_created===false,"strict current physical plan schema");
  const parts=pm.complete_ordered_parts;check(parts.length===7,"seven complete physical plan parts");
  let offset=0;const partRaws=[];
  for(const q of parts){const raw=take(q,"parent plan part "+q.ordinal);check(q.ordinal===partRaws.length&&q.start===offset&&q.end_exclusive===offset+U.identity(raw).bytes,"exact physical plan part order "+q.ordinal);partRaws.push(raw);offset=q.end_exclusive;}
  const praw=partRaws.join("");check(same(U.identity(praw),I.plan)&&same(U.identity(praw),C.complete_plan_identity),"entire parent plan reconstructed without logical GET");
  const P=JSON.parse(praw),names=A.complete_replacements.map(x=>x.name);
  check(A.schema==="heptatorch.parameter-local-reference.complete-function-component.v1"&&A.status==="SOURCE_CANDIDATE_NATIVE_PENDING"&&A.actual_compiler===false&&A.actual_native===false&&A.actual_CPython===false&&A.complete_replacements.length===1&&A.complete_additions.length===0&&A.moves.length===0,"only one final replacement; no functions or moves added");
  check(equal(names,["leaf_requires_grad"])&&A.call_delta===1&&A.core_definition_delta===0&&equal(A.new_imports,[])&&I.authored_publication_commit==="02b65f811034339f12450b69e0ff511ebba140c4","exact final name, one call, unchanged population and published authored dependency");
  check(K.replacements.length===12&&K.additions.length===0&&K.moves.length===7&&C.complete_counts.core_functions===4005&&C.complete_counts.native_definitions===4033&&C.complete_counts.global_exports===4016,"exact R5 core and cumulative population");
  check(C.complete_counts.all_calls===45255&&C.complete_counts.external_calls===31700&&C.qualification_only_counts.all_calls===45263&&C.qualification_only_counts.external_calls===31707,"exact two parent graph call populations");
  check(I.records.length===64&&equal(I.records.map(x=>x.name),C.complete_units.map(x=>x.name))&&equal(I.records.map(x=>x.name),P.unit_roster.map(x=>x.name)),"all64 actual ordered parent units");
  const oldUnits=[],oldByName={},oldRaw={},coreBodies={},coreHomes={},coreRows={},providers={};
  for(let i=0;i<I.records.length;i++){
   const q=I.records[i],raw=take(q,"parent unit "+q.name),p=T.parse(raw),header=q.name==="rng03"?"tensor_rng_frozen03":q.name==="owners"?"tensor_generator_owners01":q.name;
   check(same(p.identity,C.complete_units[i])&&p.name===header,"whole unit and actual program header "+q.name);
   p.program_header=p.name;p.name=q.name;oldUnits.push(p);oldByName[q.name]=p;oldRaw[q.name]=raw;
   const roster=P.unit_roster[i],defs=p.rows.filter(r=>!r.external);
   check(equal(defs.map(r=>r.name),roster.definition_order)&&equal(p.exports,roster.exports),"complete parent definition/export order "+q.name);
   check(equal(p.rows.filter(r=>r.external).map(r=>({name:r.name,ABI:r.ABI})),roster.imports),"complete parent external declaration order "+q.name);
   for(const name of p.exports){const row=defs.find(r=>r.name===name);check(row&&!providers[name],"one complete exported provider "+name);providers[name]={unit:q.name,row};}
   if(q.name!=="rng03"&&q.name!=="owners")for(const row of defs){check(!Object.hasOwn(coreBodies,row.name),"one current complete core body "+row.name);coreBodies[row.name]=raw.slice(row.offset,row.end);coreHomes[row.name]=q.name;coreRows[row.name]=row;}
  }
  check(Object.keys(coreBodies).length===4005&&Object.keys(providers).length===4016&&oldUnits.reduce((n,p)=>n+p.rows.filter(r=>!r.external).length,0)===4033,"complete actual core/native/export populations");
  const moduleOrder=C.packing_strategy.complete_module_order,position=Object.fromEntries(moduleOrder.map((n,i)=>[n,i]));
  check(equal(moduleOrder,I.records.map(q=>q.name))&&equal(moduleOrder,P.original_physical_unit_order),"one actual R5 module order");
  for(const p of oldUnits)for(const r of p.rows.filter(r=>r.external)){const v=providers[r.name];check(v&&v.unit!==p.name&&equal(v.row.ABI,r.ABI)&&position[v.unit]<position[p.name],"actual parent foreign provider "+p.name+"/"+r.name);}
  check(oldUnits.reduce((n,p)=>n+p.calls,0)===45255&&oldUnits.reduce((n,p)=>n+p.external_calls,0)===31700,"complete parent call census from all actual units");
  const order=P.whole_current_aggregate_definition_order,programHeader="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
  check(order.length===4005&&new Set(order).size===4005&&order.every(n=>Object.hasOwn(coreBodies,n)),"entire original aggregate order");
  const parentAggregate=programHeader+order.map(n=>coreBodies[n]).join("");
  check(same(U.identity(parentAggregate),C.complete_source_identity),"entire parent aggregate reconstructed byte-for-byte");
  const changed=new Map(),newBodies={...coreBodies},allEdits=[];let callDelta=0,instructionDelta=0;
  for(const r of A.complete_replacements){
   const home=coreHomes[r.name],old=oldByName[home],actual=coreRows[r.name];
   check(home&&same(old.identity,r.placement)&&coreBodies[r.name]===r.complete_before&&oldRaw[home].slice(r.before.start,r.before.end)===r.complete_before,"complete authored before range "+r.name);
   check(same(U.identity(r.complete_before),r.before)&&same(U.identity(r.complete_after),r.after),"complete two authored body identities "+r.name);
   const parsed=T.parse("hia-asm.v1 hepta.hia.program.v8 parameter_reply_after\n"+r.complete_after,false);
   check(parsed.rows.length===1&&parsed.rows[0].name===r.name&&equal(parsed.rows[0].ABI,actual.ABI)&&parsed.rows[0].header.trimEnd()===r.abi,"actual complete unchanged ABI "+r.name);
   let body=r.complete_before;const edits=[];
   for(const e of r.unique_literal_edits){check(body.split(e.before).length===2,"unique forward literal "+r.name);const at=body.indexOf(e.before);body=body.slice(0,at)+e.after+body.slice(at+e.before.length);edits.push({offset:at,before:e.before,after:e.after,before_identity:U.identity(e.before),after_identity:U.identity(e.after)});}
   check(body===r.complete_after,"entire forward body "+r.name);
   for(const e of edits.slice().reverse()){check(body.slice(e.offset,e.offset+e.after.length)===e.after,"exact complete reverse fragment "+r.name);body=body.slice(0,e.offset)+e.before+body.slice(e.offset+e.after.length);}
   check(body===r.complete_before,"entire reverse body "+r.name);
   changed.set(r.name,{...r,home,parsed:parsed.rows[0],edits});newBodies[r.name]=r.complete_after;allEdits.push(...edits.map(e=>({name:r.name,...e})));
   callDelta+=parsed.rows[0].calls.length-actual.calls.length;instructionDelta+=parsed.rows[0].instructions-actual.instructions;
  }
  check(allEdits.length===1,"exact one authored literal edit");
  const verifierRaw=take(I.SSA,"fixed actual SSA reviewer"),SSA=new Function(verifierRaw+";return createF64ViewCloneSSAReviewer;")()(U);
  const headers=Object.fromEntries(Object.entries(providers).map(([name,p])=>[name,p.row.ABI]));
  for(const [name,row]of Object.entries(coreRows))headers[name]=row.ABI;
  const ssa=SSA.run(Object.fromEntries([...changed].map(([name,r])=>[name,r.complete_after])),headers);
  capture("complete-one-function-SSA",ssa);
  check(ssa.functions===1&&ssa.actual_native===false,"actual typed-call and local SSA review of one complete after body");
  const parentEdits=K.replacements.reduce((n,r)=>n+r.edits.length,0);check(parentEdits===26,"actual complete parent literal edit census");
  const affected=[...new Set([...changed.values()].map(x=>x.home))].sort();
  check(equal(affected,["main_callforward_3908_v1_54"]),"exact one changed unit");
  const resolveProvider=providers.resolve_handle,resolveImport=oldByName.main_callforward_3908_v1_54.rows.find(r=>r.external&&r.name==="resolve_handle");
  check(resolveProvider&&resolveImport&&equal(resolveProvider.row.ABI,resolveImport.ABI)&&position[resolveProvider.unit]<position.main_callforward_3908_v1_54,"real unchanged resolve_handle provider and already declared complete ABI");
  const newUnits=[],newRaw={},unitRows=[],unitInverse=[],addedDeclarations=[],functionRows=[];
  for(const p of oldUnits){
   const defs=p.rows.filter(r=>!r.external),oldOrder=defs.map(r=>r.name);let raw=oldRaw[p.name],localOrder=oldOrder.slice(),added=[];
   if(affected.includes(p.name)){
    const local=new Set(oldOrder),imported=new Set(p.rows.filter(r=>r.external).map(r=>r.name));
    const calls=oldOrder.flatMap(n=>(changed.get(n)?.parsed||coreRows[n]).calls);
    const needed=[...new Set(calls)].filter(n=>!local.has(n)&&!imported.has(n)).sort();
    for(const name of needed){const v=providers[name];check(v&&position[v.unit]<position[p.name],"exact earlier new import provider "+p.name+"/"+name);const declaration=v.row.header.replace(/entry\([^)]*\)\n$/,"external()\n");added.push(declaration);addedDeclarations.push({consumer:p.name,name,provider:v.unit,ABI:v.row.ABI,declaration});}
    const busy=new Set(),done=new Set();localOrder=[];
    function visit(name){if(done.has(name))return;check(!busy.has(name),"acyclic affected local definition "+p.name+"/"+name);busy.add(name);for(const callee of(changed.get(name)?.parsed||coreRows[name]).calls)if(local.has(callee))visit(callee);busy.delete(name);done.add(name);localOrder.push(name);}
    for(const name of oldOrder)visit(name);
    check(localOrder.length===oldOrder.length&&new Set(localOrder).size===oldOrder.length,"complete local topological permutation "+p.name);
    raw=raw.slice(0,p.first_body_offset)+added.join("")+localOrder.map(n=>newBodies[n]).join("");
   }
   const parsed=affected.includes(p.name)?T.parse(raw):p;parsed.program_header=p.program_header;parsed.name=p.name;
   check(parsed.identity.bytes<=1048576&&parsed.rows.length<=256&&parsed.rows.filter(r=>!r.external).length<=256&&parsed.blocks<=2560&&parsed.instructions<=8192,"all original complete unit caps "+p.name);
   check(equal(parsed.exports,p.exports),"complete export envelope unchanged "+p.name);
   const afterDefs=parsed.rows.filter(r=>!r.external);
   check(equal(afterDefs.map(r=>r.name).slice().sort(),oldOrder.slice().sort()),"no local body added removed or moved "+p.name);
   for(const row of defs){const after=afterDefs.find(r=>r.name===row.name),body=raw.slice(after.offset,after.end),before=oldRaw[p.name].slice(row.offset,row.end),expected=changed.get(row.name)?.complete_after||before;
    check(body===expected&&equal(after.ABI,row.ABI),"whole expected body and ABI "+p.name+"/"+row.name);
    functionRows.push({unit:p.name,name:row.name,before:row.identity,after:after.identity,classification:changed.has(row.name)?"EXACT_REVERSIBLE_REPLACEMENT":"WHOLE_UNCHANGED"});
   }
   let restored=oldRaw[p.name];
   if(affected.includes(p.name)){const bodiesByName=Object.fromEntries(afterDefs.map(r=>[r.name,raw.slice(r.offset,r.end)]));for(const [name,r]of changed)if(r.home===p.name)bodiesByName[name]=r.complete_before;restored=oldRaw[p.name].slice(0,p.first_body_offset)+oldOrder.map(n=>bodiesByName[n]).join("");}
   check(restored===oldRaw[p.name],"entire original R5 unit restored "+p.name);
   unitInverse.push({name:p.name,before:p.identity,after:parsed.identity,whole_unchanged:raw===oldRaw[p.name],old_complete_envelope:affected.includes(p.name)?oldRaw[p.name].slice(0,p.first_body_offset):null,original_definition_order:oldOrder,after_definition_order:afterDefs.map(r=>r.name),added_external_declarations:added,complete_inverse_equal:true});
   newUnits.push(parsed);newRaw[p.name]=raw;unitRows.push({name:p.name,pin:parsed.identity,whole_unchanged:raw===oldRaw[p.name],definitions:afterDefs.length,signatures:parsed.rows.length,blocks:parsed.blocks,instructions:parsed.instructions,all_calls:parsed.calls,external_calls:parsed.external_calls});
   if(affected.includes(p.name))capture("complete-unit:"+p.name,raw);
  }
  check(addedDeclarations.length===0&&callDelta===1&&instructionDelta===1,"no new declarations and exactly one added call instruction");
  check(unitRows.filter(r=>!r.whole_unchanged).length===1&&unitRows.filter(r=>r.whole_unchanged).length===63,"exact current changed and whole-unchanged unit partition");
  capture("complete-unit-inverse",unitInverse);capture("complete-function-correspondence",functionRows);capture("complete-normalized-edits",allEdits);
  const main=T.graph(newUnits);capture("complete-main-graph",main);
  check(main.all_calls===45255+callDelta&&main.complete_core_definitions.length===4005,"actual complete main graph and exact body-call delta");
  for(const [name,deps]of Object.entries(main.complete_module_dependencies))for(const dep of deps)check(position[dep]<position[name],"actual complete graph earlier module "+name+"/"+dep);
  const pp=T.parse(probeRaw);check(pp.name==="tensor_generator_owners01"&&same(pp.identity,C.owners_probe_storage),"whole original qualification probe");
  pp.program_header=pp.name;pp.name="owners";const probeUnits=newUnits.map(p=>p.name==="owners"?pp:p),probe=T.graph(probeUnits);capture("complete-probe-graph",probe);
  check(probe.all_calls-main.all_calls===8&&probe.external_calls-main.external_calls===7,"exact unchanged qualification extra-call population");
  for(const p of probeUnits)check(p.identity.bytes<=1048576&&p.rows.length<=256&&p.rows.filter(r=>!r.external).length<=256&&p.blocks<=2560&&p.instructions<=8192,"all original probe compiler budgets "+p.name);
  check(main.external_calls<32768&&probe.external_calls<32768,"both original strict external call caps");
  const allAfterRows=Object.fromEntries(newUnits.filter(p=>p.name!=="rng03"&&p.name!=="owners").flatMap(p=>p.rows.filter(r=>!r.external).map(r=>[r.name,r]))),visiting=new Set(),finished=new Set(),topological=[];
  function visitCore(name){if(finished.has(name))return;check(!visiting.has(name),"complete acyclic core function "+name);visiting.add(name);for(const target of allAfterRows[name].calls)if(Object.hasOwn(allAfterRows,target))visitCore(target);visiting.delete(name);finished.add(name);topological.push(name);}
  for(const name of order)visitCore(name);check(topological.length===4005,"all4005 complete topological definitions");
  const aggregate=programHeader+order.map(n=>newBodies[n]).join(""),restoredAggregate=programHeader+order.map(n=>changed.has(n)?changed.get(n).complete_before:newBodies[n]).join("");
  check(restoredAggregate===parentAggregate&&same(U.identity(restoredAggregate),C.complete_source_identity),"complete aggregate inverse back to exact R5");
  const parsedAggregate=T.parse(aggregate,false);check(parsedAggregate.rows.length===4005&&parsedAggregate.calls===main.all_calls-105,"entire actual aggregate and original support call relation");
  check(functionRows.length===4033&&functionRows.filter(r=>r.classification==="EXACT_REVERSIBLE_REPLACEMENT").length===1&&functionRows.filter(r=>r.classification==="WHOLE_UNCHANGED").length===4032,"all native function bodies classified exactly");
  capture("complete-aggregate",aggregate);
  const result={schema:"heptatorch.current4005.parameter-reply-source-composition.v1",status:"PASS_COMPLETE_SUCCESSOR_SOURCE_IMAGE",checks:checks.length,complete_checks:checks,complete_inputs:inputs,parent_source:C.source,parent_source_contract:U.identity(sraw),parent_plan:U.identity(praw),parent_placement:U.identity(kraw),source_publication_commit:I.source_publication_commit,authored_component:U.identity(araw),source:U.identity(aggregate),core_functions:4005,native_definitions:4033,global_exports:4016,objects:64,exact_body_edits:1,replacements:1,additions:0,new_moves:0,complete_one_function_SSA:U.identity(encode(ssa)),one_function_SSA_checks:ssa.checks,changed_units:affected,whole_unchanged_units:63,complete_units:unitRows,complete_module_order:moduleOrder,complete_aggregate_definition_order:order,complete_topological_function_order:topological,main:{all_calls:main.all_calls,external_calls:main.external_calls,complete_graph:U.identity(encode(main))},probe:{all_calls:probe.all_calls,external_calls:probe.external_calls,complete_graph:U.identity(encode(probe)),unchanged_owner_probe:U.identity(probeRaw)},call_delta:callDelta,instruction_delta:instructionDelta,added_external_declarations:addedDeclarations,complete_unit_inverse:U.identity(encode(unitInverse)),complete_function_correspondence:U.identity(encode(functionRows)),complete_normalized_edits:U.identity(encode(allEdits)),complete_parent_unit_and_aggregate_inverse:true,all_hard_limits_preserved:true,cumulative_inverse:{replacements:K.replacements.length+changed.size,exact_edits:parentEdits+allEdits.length,additions:K.additions.length,moves:K.moves.length},all_R5_math_moves_retained:true,all_prior_components_unchanged:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,actual_ELF_and_stack_qualified:false};
  capture("complete-original-result",result);return result;
 }
 return Object.freeze({compose});
}
