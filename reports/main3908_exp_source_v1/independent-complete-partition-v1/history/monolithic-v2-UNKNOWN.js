async function reviewExp6Source(input,readRawPin,U,T,G,capture){
"use strict";
const checks=[],reads=[],cache=new Map(),unitEvidence=[],functionEvidence=[];
const canon=v=>JSON.stringify(stable(v));
function stable(v){if(Array.isArray(v))return v.map(stable);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])]));return v;}
const eq=(a,b)=>canon(a)===canon(b),ident=s=>U.identity(s),git=s=>G.gitBlob(T.encode(s));
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error("independent Exp6 SOURCE: "+label);}
async function get(p,label){
 need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete immutable locator "+label);
 let raw=cache.get(p.blob_sha);if(raw===undefined){raw=await readRawPin(p);cache.set(p.blob_sha,raw);}
 need(typeof raw==="string"&&eq(ident(raw),{bytes:p.bytes,sha256:p.sha256})&&git(raw)===p.blob_sha,"whole original bytes "+label);
 reads.push({role:label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;
}
function countCalls(a){const c={};for(const n of a)c[n]=(c[n]||0)+1;return Object.keys(c).sort().map(n=>[n,c[n]]);}
const NAME=/^[A-Za-z_][A-Za-z_0-9]*$/;
try{
 need(input.schema==="heptatorch.main3908-exp.independent-complete-partition-input.v1"&&input.qualification==="HOLD"&&input.actual_Python_or_compiler_or_linker_or_native_executed===false,"explicit SOURCE input and absent execution");
 const old=JSON.parse(await get(input.original_plan,"original full plan")),model=JSON.parse(await get(input.original_model,"original aggregate model"));
 const builder=await get(input.original_builder,"unchanged whole builder"),partition=await get(input.original_partition,"whole original partition"),prepare=await get(input.original_prepare,"whole original preparation");
 await get(input.source_generator,"author source generator for interface review");const authorInput=JSON.parse(await get(input.author_input,"fixed author input"));
 const parse=new Function(await get(input.parser,"independent whole unit parser")+";return parseUnit;")();
 const pm=JSON.parse(await get(input.candidate_plan_manifest,"whole four-part plan manifest"));
 need(eq(pm.whole,input.candidate_plan_whole)&&eq(pm.parts,input.candidate_plan_parts)&&pm.logical_aggregate_created===false,"whole plan contiguous storage without nonexistent aggregate fetch");
 let planRaw="",end=0;
 for(let i=0;i<pm.parts.length;i++){const p=pm.parts[i];need(p.index===i&&p.start===end&&p.end===p.start+p.bytes&&p.bytes<=800000,"whole plan contiguous part "+i);planRaw+=await get(p,"candidate plan part "+i);end=p.end;}
 need(end===pm.whole.bytes&&eq(ident(planRaw),{bytes:pm.whole.bytes,sha256:pm.whole.sha256})&&git(planRaw)===pm.whole.blob_sha,"whole reassembled plan identity");
 const plan=JSON.parse(planRaw),repairRaw=await get(input.repaired_unit,"complete finite-exp repaired unit");
 need(eq(input.original_units,authorInput.units)&&eq(input.original_units,old.unit_storage_receipts.map(r=>({...r,path:authorInput.parent_namespace+"/"+r.path}))),"complete64 original source roster and exact repository namespace from fixed plan");
 need(eq(input.candidate_units,plan.unit_storage_receipts),"complete64 candidate source roster from complete new plan");
 const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
 const packing={functions:65,blocks:1000,instructions:3600};
 need(eq(old.unchanged_original_builder_limits,limits)&&eq(plan.unchanged_original_builder_limits,limits)&&eq(old.unchanged_original_packing_limits,packing)&&eq(plan.unchanged_original_packing_limits,packing),"every original source/object/link/stack and packing limit unchanged");
 need(partition.includes("for called in sorted(set(build.CALL.findall(core[name]))):")&&partition.includes("for name in core:\n        visit(name)")&&partition.includes('assigned[callee] <= index')&&partition.includes('module = f"{prefix}_{i:02d}"'),"original deterministic DFS plus fixed old naming and forward dependency gate read as complete source");
 need(builder.includes('require(ready, "cyclic module imports")')&&builder.includes('set(unit["exports"]) == unit["definitions"].keys()')&&builder.includes('runtime["definitions"].get(function) == body')&&builder.includes('actual == sig and provider != entry["name"]'),"whole original builder retains all-body export uniqueness typed ABI and acyclic gates");
 need(prepare.includes("--check-only")&&prepare.includes("SOURCE_CHECKED_NATIVE_NOT_RUN"),"whole prior preparation uses source-only builder admission");
 const oldUnits=new Map(),newUnits=new Map();
 function parseChecked(raw,row,scope){
  need(/^[\x00-\x7f]*$/.test(raw)&&!raw.includes("\r"),scope+" whole ASCII bytes and LF source");
  const p=parse(raw),expectedName=row.name==="rng03"?"tensor_rng_frozen03":row.name==="owners"?"tensor_generator_owners01":row.name;
  need(p.name===expectedName&&p.exports.length===new Set(p.exports).size&&p.exports.every(n=>NAME.test(n)&&p.functions.some(f=>f.name===n)),scope+" actual header and unique defined exports");
  const bodyFacts=p.functions.map(f=>{
   const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\([A-Za-z_][A-Za-z_0-9]*\)\n/.exec(f.header);
   const pars=h&&h[2]?h[2].split(","):[],res=h&&h[3]?h[3].split(","):[],effects=h&&h[4]?h[4].split(","):[];
   const blocks=[...f.body.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\)$/gm)];
   return {name:f.name,ok:!!h&&pars.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x))&&pars.length<=16&&res.length<=3&&new Set(effects).size===effects.length&&blocks.length===f.blocks&&f.blocks>0&&f.blocks<=256&&blocks.every(x=>!x[2]||x[2].split(",").length<=16)&&f.calls.length===(f.body.match(/ = call\(/g)||[]).length&&f.calls.every(n=>Object.hasOwn(p.signatures,n))};
  });
  need(bodyFacts.every(x=>x.ok),scope+" every complete function header/block arity/call multiplicity and declaration");
  need(raw.length<=limits.source_bytes&&Object.keys(p.signatures).length<=limits.functions&&p.functions.reduce((s,f)=>s+f.blocks,0)<=limits.blocks&&p.functions.reduce((s,f)=>s+f.instructions,0)<=limits.instructions,scope+" all unit source signature block instruction caps");
  return {row,raw,p,fn:new Map(p.functions.map(f=>[f.name,f]))};
 }
 for(const [label,roster,dest] of [["old",input.original_units,oldUnits],["new",input.candidate_units,newUnits]]){
  need(roster.length===64&&new Set(roster.map(r=>r.name)).size===64,label+" entire64 unique modules");
  for(let i=0;i<roster.length;i++){const r=roster[i];need(r.ordinal===i,label+" unit ordinal "+i);dest.set(r.name,parseChecked(await get(r,label+" unit "+r.name),r,label+" "+r.name));}
 }
 const expectedOrder=["rng03",...Array.from({length:19},(_,i)=>"main_callforward_3908_v1_"+String(i).padStart(2,"0")),"main_callforward_3908_v1_61",...Array.from({length:42},(_,i)=>"main_callforward_3908_v1_"+String(i+19).padStart(2,"0")),"owners"];
 need(eq([...newUnits.keys()],expectedOrder)&&eq([...newUnits.keys()].sort(),[...oldUnits.keys()].sort())&&eq(plan.fixed_core_unit_order,expectedOrder.slice(1,-1)),"same exact64 unit names and explicit lawful reordered module sequence");
 const coreOld=new Map(),coreNew=new Map(),providerOld=new Map(),providerNew=new Map();
 for(const [units,core,provider,label] of [[oldUnits,coreOld,providerOld,"old"],[newUnits,coreNew,providerNew,"new"]])for(const [n,u] of units){if(n==="rng03"||n==="owners")continue;
  need(eq(u.p.exports,u.p.functions.map(f=>f.name)),label+" all core definitions exported exactly "+n);
  for(const f of u.p.functions){if(core.has(f.name))throw Error("duplicate core "+label+" "+f.name);core.set(f.name,f);provider.set(f.name,n);}
 }
 need(coreOld.size===3908&&coreNew.size===3908&&eq([...coreOld.keys()].sort(),[...coreNew.keys()].sort()),"whole3908 unique core definitions preserved without local clones");
 const sourceOrder=model.complete_candidate_call_graph.map(x=>x.name),support=newUnits.get("rng03"),external=new Set(support.p.exports);
 need(sourceOrder.length===3908&&new Set(sourceOrder).size===3908&&sourceOrder.every(n=>coreOld.has(n)),"entire original aggregate definition order");
 let originalModelOK=true;
 for(const r of model.complete_candidate_call_graph){const f=coreOld.get(r.name);originalModelOK&&=eq(f.signature,r.ABI)&&f.header===r.header&&f.blocks===r.blocks&&f.instructions===r.instructions&&eq(countCalls(f.calls),r.calls);}
 need(originalModelOK,"full original model matches complete body header ABI blocks instructions and every direct call multiplicity");
 const aggregatePrefix="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
 const aggregateOld=aggregatePrefix+sourceOrder.map(n=>coreOld.get(n).body).join(""),aggregateNew=aggregatePrefix+sourceOrder.map(n=>coreNew.get(n).body).join("");
 need(eq(ident(aggregateOld),old.source)&&eq(ident(aggregateNew),plan.source),"entire original and new aggregate reconstructed from all complete unit bodies");
 need(eq(old.source,plan.parent_source.identity)&&eq(plan.parent_source.complete_plan,input.original_plan)&&eq(plan.parent_source.complete_model,input.original_model),"actual new source names the complete original plan/model/source");
 const repaired=parse(repairRaw),repairedExp=repaired.functions.find(f=>f.name==="expf");
 const changedFunctions=[],moved=[];
 for(const n of sourceOrder){
  const a=coreOld.get(n),b=coreNew.get(n),changed=a.body!==b.body;
  need(eq(a.signature,b.signature),"complete old/new typed ABI "+n);
  if(changed)changedFunctions.push(n);if(providerOld.get(n)!==providerNew.get(n))moved.push(n);
  functionEvidence.push({name:n,old_module:providerOld.get(n),new_module:providerNew.get(n),before:ident(a.body),after:changed?ident(b.body):null,changed,original_ABI:a.signature,old_calls:a.calls.length,new_calls:b.calls.length,old_offset:a.offset,new_offset:b.offset});
 }
 need(eq(changedFunctions,["expf"])&&coreNew.get("expf").body===repairedExp.body&&coreOld.get("expf").body.slice(0,870)===repairedExp.body.slice(0,870),"single complete expf replacement and original870B special-value guard");
 need(aggregateNew.replace(repairedExp.body,coreOld.get("expf").body)===aggregateOld&&aggregateOld.replace(coreOld.get("expf").body,repairedExp.body)===aggregateNew,"entire aggregate forward and exact whole reverse");
 const oldDFS=[],newDFS=[];
 function dfs(core,out){const active=new Set(),done=new Set();function visit(n){if(external.has(n))return;if(!core.has(n)||active.has(n))throw Error("missing/cyclic function "+n);if(done.has(n))return;active.add(n);for(const c of [...new Set(core.get(n).calls)].sort())visit(c);active.delete(n);done.add(n);out.push(n);}for(const n of sourceOrder)visit(n);}
 dfs(coreOld,oldDFS);dfs(coreNew,newDFS);
 need(eq(oldDFS,old.whole_original_topological_function_order)&&eq(newDFS,plan.whole_original_topological_function_order)&&newDFS.length===3908,"full original deterministic DFS reproduced on both complete aggregates");
 need(eq(newDFS,plan.complete_grouping.whole_original_topological_function_order),"new grouping shares exact complete3908 traversal order");

 const pos=new Map(newDFS.map((n,i)=>[n,i])),rank=new Map(expectedOrder.map((n,i)=>[n,i]));
 const providers=new Map(),dep={},metrics=[],oldMetrics=[],changedUnits=[],unchangedUnits=[];
 let totalCalls=0,externalCalls=0,imports=0,definitions=0,exports=0,blocks=0,instructions=0;
 for(const [n,u] of newUnits)for(const f of u.p.exports){need(!providers.has(f),"unique global export "+f);providers.set(f,{module:n,f:u.fn.get(f)});exports++;}
 const groupChanges=[],reemitRows=[];
 for(let i=0;i<expectedOrder.length;i++){
  const n=expectedOrder[i],a=oldUnits.get(n),b=newUnits.get(n),names=b.p.functions.map(f=>f.name),local=new Set(names),core=n!=="rng03"&&n!=="owners";
  let calls=0,ext=0;for(const f of b.p.functions){calls+=f.calls.length;ext+=f.calls.filter(c=>!local.has(c)).length;}
  const ob=a.p.functions.reduce((s,f)=>s+f.calls.length,0),ol=new Set(a.p.functions.map(f=>f.name)),oe=a.p.functions.reduce((s,f)=>s+f.calls.filter(c=>!ol.has(c)).length,0);
  metrics.push({name:n,all_call_sites:calls,predicted_external_call_sites:ext});oldMetrics.push({name:n,all_call_sites:ob,predicted_external_call_sites:oe});
  const actual={name:n,path:"units/"+n+".hepta",source:ident(b.raw),functions:names.length,signatures:Object.keys(b.p.signatures).length,blocks:b.p.functions.reduce((s,f)=>s+f.blocks,0),instructions:b.p.functions.reduce((s,f)=>s+f.instructions,0),exports:b.p.exports,imports:Object.fromEntries(b.p.imports.map(r=>[r.name,r.signature])),complete_defined_function_order:names};
  const oldActual={name:n,path:"units/"+n+".hepta",source:ident(a.raw),functions:a.p.functions.length,signatures:Object.keys(a.p.signatures).length,blocks:a.p.functions.reduce((s,f)=>s+f.blocks,0),instructions:a.p.functions.reduce((s,f)=>s+f.instructions,0),exports:a.p.exports,imports:Object.fromEntries(a.p.imports.map(r=>[r.name,r.signature])),complete_defined_function_order:a.p.functions.map(f=>f.name)};
  need(eq(actual,plan.unit_roster[i])&&eq(oldActual,old.unit_roster.find(x=>x.name===n)),"whole old/new parsed roster population source ABI and cost "+n);
  const importFacts=b.p.imports.map(r=>{const p=providers.get(r.name);return {name:r.name,provider:p?.module,ABI:r.signature,ok:!!p&&p.module!==n&&eq(p.f.signature,r.signature)&&rank.get(p.module)<i};});
  need(importFacts.every(r=>r.ok),"every typed external declaration has unique preceding provider "+n);
  dep[n]=[...new Set(importFacts.map(x=>x.provider))].sort();
  if(core){
   need(names.length>0&&names.length<=65&&actual.blocks<=1000&&actual.instructions<=3600&&eq(names,[...names].sort((x,y)=>pos.get(x)-pos.get(y))),"original frozen packing and deterministic topology within "+n);
   need(eq(names,plan.complete_grouping.complete_groups[i-1]),"full explicit group membership at module index "+n);
   const targets=[...new Set(b.p.functions.flatMap(f=>f.calls))];
   need(new Set([...names,...targets]).size<=256&&targets.every(c=>external.has(c)||rank.get(providerNew.get(c))<=i),"original signature union and assigned callee forward constraint "+n);
   const decl=targets.filter(c=>!local.has(c)).sort().map(c=>{
    const f=external.has(c)?support.fn.get(c):coreNew.get(c);
    if(!f)throw Error("missing external declaration source "+c);
    return f.header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/," external()\n");
   }).join("");
   const emitted="hia-asm.v1 hepta.hia.program.v8 "+n+"\nexports("+names.join(",")+")\n"+decl+names.map(x=>coreNew.get(x).body).join("");
   need(emitted===b.raw,"complete unit emission byte equality "+n);
   const oldNames=a.p.functions.map(f=>f.name),oldTargets=[...new Set(a.p.functions.flatMap(f=>f.calls))],oldLocal=new Set(oldNames);
   const oldDecl=oldTargets.filter(c=>!oldLocal.has(c)).sort().map(c=>(external.has(c)?oldUnits.get("rng03").fn.get(c):coreOld.get(c)).header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/," external()\n")).join("");
   const reverse="hia-asm.v1 hepta.hia.program.v8 "+n+"\nexports("+oldNames.join(",")+")\n"+oldDecl+oldNames.map(x=>coreOld.get(x).body).join("");
   need(reverse===a.raw,"full original unit re-emission exact reverse "+n);
   reemitRows.push({name:n,forward:ident(emitted),reverse:ident(reverse)});
   if(!eq(oldNames,names))groupChanges.push({name:n,complete_before_order:oldNames,complete_after_order:names,membership_changed:!eq([...oldNames].sort(),[...names].sort())});
   blocks+=actual.blocks;instructions+=actual.instructions;
  }else need(a.raw===b.raw,"complete original support preserved "+n);
  const changed=a.raw!==b.raw;(changed?changedUnits:unchangedUnits).push(n);
  unitEvidence.push({name:n,old_ordinal:input.original_units.findIndex(x=>x.name===n),new_ordinal:i,before:a.row,after:b.row,changed,whole_emitted_forward_equal:true,whole_original_reverse_equal:true,complete_defined_function_order:names,functions:actual.functions,signatures:actual.signatures,blocks:actual.blocks,instructions:actual.instructions,all_calls:calls,external_calls:ext,complete_dependencies:dep[n],complete_import_facts:importFacts});
  totalCalls+=calls;externalCalls+=ext;imports+=b.p.imports.length;definitions+=names.length;
 }
 need(eq([...changedUnits].sort(),["02","19","34","35","60","61"].map(s=>"main_callforward_3908_v1_"+s).sort())&&unchangedUnits.length===58,"exact six changed and58 entire unchanged units");
 need(eq(metrics,plan.complete_unit_call_metrics)&&eq(oldMetrics.slice().sort((a,b)=>a.name.localeCompare(b.name)),old.complete_unit_call_metrics.slice().sort((a,b)=>a.name.localeCompare(b.name))),"all64 original/new call metrics and full multiplicities");
 need(eq(dep,plan.module_dependencies),"entire64 actual external-provider graph equals plan");
 let resolved=new Set(),layers=[];
 while(resolved.size<64){const layer=expectedOrder.filter(n=>!resolved.has(n)&&dep[n].every(d=>resolved.has(d)));need(layer.length>0,"original builder acyclic gate stage "+layers.length);layers.push(layer);for(const n of layer)resolved.add(n);}
 need(totalCalls===43561&&externalCalls===32729&&externalCalls<32768&&imports===6085&&definitions===3936&&exports===3919,"full new64 call/signature/export census and strict original global limit");
 need(plan.total_call_sites===totalCalls&&plan.predicted_external_call_sites===externalCalls&&plan.total_native_defined_functions===definitions&&plan.global_exports===exports&&plan.complete_import_declarations_checked===imports,"all top-level plan census fields match complete sources");
 need(eq(plan.source_call_prediction,{actual_ELF_relocation_rows_received:false,all_calls:totalCalls,external_calls:externalCalls,original_global_prediction_accepted:true,original_strict_threshold:32768}),"source prediction fields retain exact strict gate and absent actual ELF");
 const relocationFacts=moved.map(n=>({name:n,before_module:providerOld.get(n),after_module:providerNew.get(n),complete_body_identity:ident(coreOld.get(n).body),ABI:coreOld.get(n).signature,body_changed:false}));
 need(moved.length===19&&moved.every(n=>coreOld.get(n).body===coreNew.get(n).body),"all19 relocations preserve full original definition bytes");
 need(eq(relocationFacts.slice().sort((a,b)=>a.name.localeCompare(b.name)),plan.exp_arithmetic_repair.complete_body_relocations.slice().sort((a,b)=>a.name.localeCompare(b.name))),"entire19 relocation ledger matches actual complete bodies");
 const callableNames=sourceOrder.filter(n=>coreOld.get(n).calls.includes("expf"));
 const callerFacts=callableNames.map(n=>({name:n,original_module:providerOld.get(n),current_module:providerNew.get(n),multiplicity:coreOld.get(n).calls.filter(c=>c==="expf").length,body:ident(coreOld.get(n).body),complete_body_unchanged:coreOld.get(n).body===coreNew.get(n).body}));
 need(callableNames.length===16&&callerFacts.reduce((s,x)=>s+x.multiplicity,0)===17&&callerFacts.every(x=>x.complete_body_unchanged)&&eq(callerFacts,plan.exp_arithmetic_repair.complete_original_callers),"all16 complete caller bodies and17 expf sites are unchanged");
 const onlyOrder=groupChanges.filter(x=>!x.membership_changed);
 need(eq(onlyOrder.map(x=>x.name),["main_callforward_3908_v1_02"]),"unit02 is the sole changed unit with unchanged membership and reordered bodies");
 const s02=onlyOrder[0];
 need(s02.complete_before_order.indexOf("scale2f")===9&&s02.complete_after_order.indexOf("scale2f")===62,"original deterministic DFS moves scale2f from position9 to62");
 need(newUnits.get("main_callforward_3908_v1_19").raw===repairRaw,"exact frozen numerical repair body and complete unit19 afterimage");
 const cfgBefore=old.complete_grouping.complete_config,cfgAfter=plan.complete_grouping.complete_config;
 const allowedConfig=new Set(["profile","source"]);need(Object.keys(cfgBefore).length===Object.keys(cfgAfter).length&&Object.keys(cfgBefore).every(k=>allowedConfig.has(k)||eq(cfgBefore[k],cfgAfter[k]))&&eq(cfgAfter.source,plan.source)&&cfgAfter.profile===plan.profile,"all original packing configuration fields unchanged except explicit profile/source");
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:plan.profile,runtime:{path:"runtime.hepta",sha256:plan.source.sha256,functions:3908,blocks,instructions},units:plan.unit_roster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))};
 const manifestRaw=JSON.stringify(stable(manifest),null,2)+"\n";
 need(eq(manifest,plan.manifest)&&manifestRaw===plan.manifest_raw&&eq(ident(manifestRaw),plan.manifest_identity),"whole build manifest object exact canonical raw and identity");
 need(plan.complete_function_count===3908&&plan.complete_core_bodies_matched===3908&&plan.units_planned===64&&plan.all_core_bodies_matched===true&&plan.all_original_core_function_ABIs_preserved===true,"explicit source completeness flags substantively recomputed");
 need(plan.qualification==="HOLD"&&plan.native_linker_requirement.qualification==="HOLD"&&plan.native_linker_requirement.actual_binary_identity===null&&plan.native_linker_requirement.actual_full_native_receipt_required===true&&plan.exp_arithmetic_repair.actual_native_source_receipt===null&&plan.exp_arithmetic_repair.old_image_qualification_transferred===false,"all real native/image/ELF/stack/caller/application qualifications remain HOLD");
 need(["Torch_executed","compiler_executed","linker_executed","native_executed","original_Python_builder_check_sources_executed","actual_ELF_relocation_rows_received"].every(k=>plan[k]===false),"SOURCE is not CPython compiler linker image or application execution");
 const result={schema:"heptatorch.main3908-exp.independent-complete-partition-review.v1",status:"PASS_COMPLETE_SOURCE_STRUCTURE_ONLY_NATIVE_HOLD",checks:checks.length,complete_checks:checks,complete_read_roster:reads,original_aggregate:ident(aggregateOld),candidate_aggregate:ident(aggregateNew),complete_aggregate_definition_order:sourceOrder,complete_original_DFS:oldDFS,complete_candidate_DFS:newDFS,whole_original_builder:input.original_builder,whole_original_partition:input.original_partition,whole_original_prepare:input.original_prepare,complete_candidate_plan:input.candidate_plan_whole,complete64_module_order:expectedOrder,complete64_source_evidence:unitEvidence,complete3908_body_ABI_and_source_associations:functionEvidence,complete62_forward_and_reverse_emission:reemitRows,complete_group_order_and_membership_changes:groupChanges,changed_complete_units:changedUnits,unchanged_complete_units:unchangedUnits,complete_dependency_graph:dep,complete_acyclic_layers:layers,complete19_body_relocations:relocationFacts,complete16_original_caller_bodies_17_sites:callerFacts,counts:{core:3908,defined:definitions,exports,imports,calls:totalCalls,external_calls:externalCalls,strict_threshold:32768,maximum_additional_external_calls:32767-externalCalls,objects:64,remaining_object_slots:0,core_blocks:blocks,core_instructions:instructions},original_limits:limits,original_packing:packing,manifest:ident(manifestRaw),qualified_scope:"Full SOURCE identities, deterministic DFS, unique bodies, ABI/dependency graph, emission reverse and static budgets only.",pending:["New CPython prepare/partition wrapper interface review and real source execution","Actual native64 compiler/linker, ELF relocation and machine-stack checks","All affected17-site caller regression source admissions and actual results","New application/image qualifications and numerical claims outside previous finite SOURCE sample"],five_unit_static_proposal_is_not_final_partition:true,mathematical_tests_reexecuted:false,author_126769_result_replayed:false,original_payload_or_log_read:false,Python_or_HIA_or_native_or_Torch_executed:false,qualification:"HOLD"};
 const raw=JSON.stringify(result,null,2)+"\n";if(capture)await capture("complete-independent-source-review",raw);return result;
}catch(error){
 const failure={schema:"heptatorch.main3908-exp.independent-review-failure.v1",status:"FAIL_SOURCE_REVIEW",error:{type:error===null?"null":typeof error,name:error?.name??null,message:error?.message??String(error),stack:error?.stack??null},complete_checks:checks,complete_read_roster:reads,complete_completed_unit_evidence:unitEvidence,complete_completed_function_evidence:functionEvidence,actual_execution:false};
 if(capture)await capture("complete-independent-source-review-failure",JSON.stringify(failure,null,2)+"\n");throw error;
}
}
