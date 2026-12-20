async function reviewExp6Delta(packet,read,U,T,G,capture){
"use strict";
const checks=[],reads=[];function stable(v){if(Array.isArray(v))return v.map(stable);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])]));return v;}
const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b)),id=r=>U.identity(r);
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error("Exp6 delta SOURCE: "+label);}
async function get(p,label){const raw=await read(p);need(typeof raw==="string"&&eq(id(raw),{bytes:p.bytes,sha256:p.sha256})&&G.gitBlob(T.encode(raw))===p.blob_sha,"complete identity "+label);reads.push({role:label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;}
async function parts(p,label){const m=JSON.parse(await get(p,label+" manifest"));let raw="",end=0;for(let i=0;i<m.parts.length;i++){const r=m.parts[i];need(r.index===i&&r.start===end&&r.end===r.start+r.bytes&&r.bytes<=800000,"complete contiguous "+label+" "+i);raw+=await get(r,label+" part "+i);end=r.end;}need(end===m.whole.bytes&&eq(id(raw),{bytes:m.whole.bytes,sha256:m.whole.sha256})&&G.gitBlob(T.encode(raw))===m.whole.blob_sha,"whole "+label+" from allparts");return {manifest:m,raw};}
try{
 const I=JSON.parse(await get(packet.source_input,"full independent source input"));await get(packet.phase_program,"bounded phase source");
 const a=await parts(packet.old_phase,"original phase"),b=await parts(packet.new_phase,"candidate phase"),A=JSON.parse(a.raw),B=JSON.parse(b.raw);
 need(A.phase==="old"&&B.phase==="new"&&A.status==="PASS_COMPLETE_SOURCE_PHASE_ONLY"&&B.status===A.status&&A.checks===709&&B.checks===720&&A.complete_checks.every(x=>x.passed===true)&&B.complete_checks.every(x=>x.passed===true),"both complete bounded SOURCE phase results");
 const old=JSON.parse(await get(I.original_plan,"original plan")),q=await parts(I.candidate_plan_manifest,"candidate plan"),plan=JSON.parse(q.raw);
 const authorInput=JSON.parse(await get(I.author_input,"author fixed source input"));
 const generator=await get(I.source_generator,"complete author generator"),builder=await get(I.original_builder,"complete unchanged builder"),partition=await get(I.original_partition,"complete original partition"),prepare=await get(I.original_prepare,"complete original preparation");
 const parse=new Function(await get(I.parser,"complete original independent parser")+";return parseUnit;")();
 const oldMap=new Map(A.complete64_units.map(x=>[x.pin.name,x])),newMap=new Map(B.complete64_units.map(x=>[x.pin.name,x])),oldCore=new Map(),newCore=new Map();
 for(const [phase,dest] of [[A,oldCore],[B,newCore]])for(const u of phase.complete64_units.slice(1,-1))for(const f of u.complete_functions){if(dest.has(f.name))throw Error("duplicate core evidence");dest.set(f.name,{unit:u.pin.name,...f});}
 need(oldCore.size===3908&&newCore.size===3908&&eq([...oldCore.keys()].sort(),[...newCore.keys()].sort())&&eq(A.complete_aggregate_definition_order,B.complete_aggregate_definition_order),"same3908 and exact aggregate definition insertion order");
 const changes=[],moved=[],ABIissues=[],changedUnits=[],unchangedUnits=[];
 for(const n of A.complete_aggregate_definition_order){const x=oldCore.get(n),y=newCore.get(n);if(!eq(x.ABI,y.ABI))ABIissues.push(n);if(!eq(x.body,y.body))changes.push(n);if(x.unit!==y.unit)moved.push({name:n,before_module:x.unit,after_module:y.unit,complete_body_identity:x.body,ABI:x.ABI,body_changed:!eq(x.body,y.body)});}
 need(ABIissues.length===0&&eq(changes,["expf"])&&moved.length===19&&moved.every(x=>x.body_changed===false),"all3908 ABI unchanged only expf body change and exact19 unchanged relocations");
 for(const [n,u] of newMap){const o=oldMap.get(n);need(!!o,"same existing module "+n);(u.pin.blob_sha===o.pin.blob_sha?unchangedUnits:changedUnits).push(n);}
 need(eq(changedUnits.slice().sort(),["02","19","34","35","60","61"].map(x=>"main_callforward_3908_v1_"+x).sort())&&unchangedUnits.length===58,"six actual whole-unit changes and58 full-byte identity-preserved units");
 const beforeRaw={},afterRaw={},beforeParsed={},afterParsed={},beforeFns=new Map(),afterFns=new Map();
 for(const n of changedUnits){
  beforeRaw[n]=await get(oldMap.get(n).pin,"complete before "+n);afterRaw[n]=await get(newMap.get(n).pin,"complete after "+n);
  beforeParsed[n]=parse(beforeRaw[n]);afterParsed[n]=parse(afterRaw[n]);
  for(const f of beforeParsed[n].functions){if(beforeFns.has(f.name))throw Error("duplicate six before");beforeFns.set(f.name,f);}
  for(const f of afterParsed[n].functions){if(afterFns.has(f.name))throw Error("duplicate six after");afterFns.set(f.name,f);}
 }
 need(eq([...beforeFns.keys()].sort(),[...afterFns.keys()].sort()),"complete six-unit relocation closure has identical definition population");
 for(const [n,f] of beforeFns){const g=afterFns.get(n);need(eq(f.signature,g.signature)&&(n==="expf"||f.body===g.body),"exact whole function bytes across six-unit forward/reverse "+n);}
 const repair=await get(I.repaired_unit,"fixed numerical unit19"),repaired=parse(repair).functions.find(f=>f.name==="expf");
 need(afterRaw.main_callforward_3908_v1_19===repair&&afterFns.get("expf").body===repaired.body&&beforeFns.get("expf").body.slice(0,870)===repaired.body.slice(0,870),"actual repaired unit19 exact and full870B old special-value prefix");
 const supportOld=new Map(A.complete64_units[0].complete_functions.map(f=>[f.name,f])),supportNew=new Map(B.complete64_units[0].complete_functions.map(f=>[f.name,f])),exported=new Set(A.complete64_units[0].exports);
 const wholeImageEdits=[];
 for(const [phase,label,maps,fnMap,coreMap,sup,raws] of [[A,"before",beforeParsed,beforeFns,oldCore,supportOld,beforeRaw],[B,"after",afterParsed,afterFns,newCore,supportNew,afterRaw]]){
  for(const u of phase.complete64_units.slice(1,-1)){
   const names=u.complete_functions.map(f=>f.name),local=new Set(names),targets=[...new Set(u.complete_functions.flatMap(f=>f.calls))].filter(n=>!local.has(n)).sort();
   const declarationHeaders=targets.map(n=>(exported.has(n)?sup.get(n):coreMap.get(n)).header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/," external()\n"));
   need(eq(u.imports.map(r=>r.name),targets)&&eq(u.imports.map(r=>r.complete_header),declarationHeaders),"all original provider header-derived declarations "+label+" "+u.pin.name);
   if(changedUnits.includes(u.pin.name)){
    const raw="hia-asm.v1 hepta.hia.program.v8 "+u.pin.name+"\nexports("+names.join(",")+")\n"+declarationHeaders.join("")+names.map(n=>fnMap.get(n).body).join("");
    need(raw===raws[u.pin.name],"complete re-emission byte equality "+label+" "+u.pin.name);
   }
  }
 }
 for(const n of changedUnits){wholeImageEdits.push({name:n,complete_before_pin:oldMap.get(n).pin,complete_after_pin:newMap.get(n).pin,complete_before_definition_order:beforeParsed[n].functions.map(f=>f.name),complete_after_definition_order:afterParsed[n].functions.map(f=>f.name),original_only_changed_body:n==="main_callforward_3908_v1_19"?"expf":null,whole_forward_and_reverse_reemitted:true});}
 need(eq(moved.slice().sort((a,b)=>a.name.localeCompare(b.name)),plan.exp_arithmetic_repair.complete_body_relocations.slice().sort((a,b)=>a.name.localeCompare(b.name))),"all19 exact plan relocation entries including complete body identity and ABI");
 const expectedOrder=["rng03",...Array.from({length:19},(_,i)=>"main_callforward_3908_v1_"+String(i).padStart(2,"0")),"main_callforward_3908_v1_61",...Array.from({length:42},(_,i)=>"main_callforward_3908_v1_"+String(i+19).padStart(2,"0")),"owners"];
 need(eq(B.complete64_units.map(u=>u.pin.name),expectedOrder)&&eq(plan.fixed_core_unit_order,expectedOrder.slice(1,-1)),"new fixed module61 placement ahead of19 all other names/order preserved");
 const orderChanges=changedUnits.filter(n=>!eq(oldMap.get(n).complete_functions.map(f=>f.name),newMap.get(n).complete_functions.map(f=>f.name))).map(n=>({name:n,before:oldMap.get(n).complete_functions.map(f=>f.name),after:newMap.get(n).complete_functions.map(f=>f.name)}));
 const s02=orderChanges.find(x=>x.name==="main_callforward_3908_v1_02");
 need(s02.before.indexOf("scale2f")===9&&s02.after.indexOf("scale2f")===62&&eq(s02.before.slice().sort(),s02.after.slice().sort()),"scale2f position9 to62 exact deterministic DFS order correction no membership change");
 let placementRaw="";await get(authorInput.placement_manifest,"previous five-unit proposal storage manifest");
 for(let i=0;i<authorInput.placement_parts.length;i++)placementRaw+=await get(authorInput.placement_parts[i],"complete previous proposal part "+i);
 need(eq(id(placementRaw),authorInput.placement_whole),"entire five-module historical proposal remains original");
 const placement=JSON.parse(placementRaw),corrections=[];
 for(const n of expectedOrder.slice(1,-1)){
  const suffix=n.slice(-2),proposed=placement.complete_candidate_module_sources[suffix],oldOrder=proposed?parse(proposed).functions.map(f=>f.name):oldMap.get(n).complete_functions.map(f=>f.name),newOrder=newMap.get(n).complete_functions.map(f=>f.name);
  if(!eq(oldOrder,newOrder))corrections.push({module:n,proposed_order:oldOrder,canonical_new_DFS_order:newOrder});
 }
 need(eq(corrections,plan.exp_arithmetic_repair.canonical_DFS_order_corrections)&&eq(corrections.map(x=>x.module).sort(),["02","60","61"].map(x=>"main_callforward_3908_v1_"+x).sort()),"all three original deterministic DFS corrections over historical static proposal");
 const callerFacts=[];
 for(const n of A.complete_aggregate_definition_order){const f=oldCore.get(n),g=newCore.get(n),multiplicity=f.calls.filter(c=>c==="expf").length;if(multiplicity)callerFacts.push({name:n,original_module:f.unit,current_module:g.unit,multiplicity,body:f.body,complete_body_unchanged:eq(f.body,g.body)});}
 need(callerFacts.length===16&&callerFacts.reduce((s,x)=>s+x.multiplicity,0)===17&&callerFacts.every(x=>x.complete_body_unchanged)&&eq(callerFacts,plan.exp_arithmetic_repair.complete_original_callers),"all16 caller bodies and17 actual source call sites unchanged");
 const limits={blocks:2560,blocks_per_function:256,functions:256,instructions:8192,link_bytes:8388608,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096},packing={blocks:1000,functions:65,instructions:3600};
 need(eq(old.unchanged_original_builder_limits,limits)&&eq(plan.unchanged_original_builder_limits,limits)&&eq(old.unchanged_original_packing_limits,packing)&&eq(plan.unchanged_original_packing_limits,packing),"every original builder and packing limit unchanged");
 const configBefore=old.complete_grouping.complete_config,configAfter=plan.complete_grouping.complete_config;
 need(eq(Object.keys(configBefore).sort(),Object.keys(configAfter).sort())&&Object.keys(configBefore).every(k=>["profile","source"].includes(k)||eq(configBefore[k],configAfter[k]))&&configAfter.profile===plan.profile&&eq(configAfter.source,plan.source),"complete frozen packing config only explicit profile/source changed");
 const coreRows=B.complete64_units.slice(1,-1),blocks=coreRows.reduce((s,u)=>s+u.blocks,0),instructions=coreRows.reduce((s,u)=>s+u.instructions,0);
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:plan.profile,runtime:{path:"runtime.hepta",sha256:B.aggregate.sha256,functions:3908,blocks,instructions},units:B.complete64_units.map(u=>({name:u.pin.name,path:"units/"+u.pin.name+".hepta",sha256:u.pin.sha256}))},manifestRaw=JSON.stringify(stable(manifest),null,2)+"\n";
 need(eq(plan.manifest,manifest)&&plan.manifest_raw===manifestRaw&&eq(plan.manifest_identity,id(manifestRaw)),"entire emitted manifest raw and metadata");
 need(plan.complete_function_count===3908&&plan.complete_core_bodies_matched===3908&&plan.global_exports===3919&&plan.total_native_defined_functions===3936&&plan.units_planned===64&&plan.total_call_sites===43561&&plan.predicted_external_call_sites===32729&&plan.complete_import_declarations_checked===6085,"all new top-level source census fields");
 need(eq(plan.source_call_prediction,{actual_ELF_relocation_rows_received:false,all_calls:43561,external_calls:32729,original_global_prediction_accepted:true,original_strict_threshold:32768})&&32729<32768,"exact unchanged strict source external-call gate no inferred new native receipt");
 need(eq(old.source,A.aggregate)&&eq(plan.source,B.aggregate)&&eq(plan.parent_source.identity,A.aggregate)&&eq(plan.parent_source.complete_plan,I.original_plan)&&eq(plan.parent_source.complete_model,I.original_model),"full aggregate/source ancestry");
 need(plan.exp_arithmetic_repair.only_changed_body==="expf"&&plan.exp_arithmetic_repair.complete_original_function_order_unchanged===true&&eq(A.complete_aggregate_definition_order,B.complete_aggregate_definition_order),"original aggregate definition order is preserved independently of changed unit DFS order");
 need(["Torch_executed","compiler_executed","linker_executed","native_executed","original_Python_builder_check_sources_executed","actual_ELF_relocation_rows_received"].every(k=>plan[k]===false)&&plan.qualification==="HOLD"&&plan.native_linker_requirement.qualification==="HOLD"&&plan.native_linker_requirement.actual_binary_identity===null&&plan.native_linker_requirement.actual_full_native_receipt_required===true&&plan.exp_arithmetic_repair.actual_native_source_receipt===null&&plan.exp_arithmetic_repair.old_image_qualification_transferred===false,"all native actual fields false/null and complete qualification HOLD");
 need(partition.includes('module = f"{prefix}_{i:02d}"')&&partition.includes("assigned[callee] <= index")&&partition.includes('total_calls == 43583')&&partition.includes("external_calls == 32732"),"old partition requires explicit new plan/naming/count adaptation without weakening forward edges");
 need(builder.includes('entries[0]["name"] == "rng03" and entries[-1]["name"] == "owners"')&&builder.includes('require(ready, "cyclic module imports")'),"original builder permits explicit core name order with original support endpoints and acyclic imports");
 await get(packet.earlier_reviewer_failure,"whole original reviewer-only failed assertion");await get(packet.reviewer_full_correction,"complete reviewer-only before/after");const interrupted=JSON.parse(await get(packet.interrupted_source_review,"interrupted pure SOURCE attempt"));
 need(interrupted.outcome==="UNKNOWN"&&interrupted.mutation_in_flight===false&&interrupted.actual_native_or_payload_or_log_or_ref===false,"interrupted SOURCE result not reclassified or repeated as actual");
 const result={schema:"heptatorch.main3908-exp.independent-six-unit-delta-review.v1",status:"PASS_COMPLETE_SIX_UNIT_SOURCE_DELTA_ONLY",checks:checks.length,complete_checks:checks,complete_read_roster:reads,original_phase:packet.old_phase,candidate_phase:packet.new_phase,complete_plan:I.candidate_plan_whole,original_aggregate:A.aggregate,new_aggregate:B.aggregate,complete_six_forward_reverse:wholeImageEdits,exact_changed_units:changedUnits,complete58_unchanged_units:unchangedUnits,only_changed_definition:"expf",complete19_original_body_relocations:moved,complete_group_order_changes:orderChanges,complete_three_proposal_DFS_corrections:corrections,complete16_callers17sites:callerFacts,all_original_builder_limits:limits,all_original_packing_limits:packing,counts:B.counts,maxima:B.maxima,capacity:{strict_external_threshold:32768,predicted_external_calls:32729,maximum_additional_external_calls:38,objects:64,remaining_object_slots:0},manifest_identity:id(manifestRaw),entire_original_builder_retained:true,original_partition_rebinding_required:true,original_Python_prepare_partition_actual_executed:false,author_126769_checks_not_replayed:true,independent_exp_numerical_checks_not_repeated:true,qualification:"HOLD",pending:["Final CPython prepare/partition/source-lock integration not yet reviewed here","Actual compilation, ELF, stack, caller regression and new native image","Original17-site regression source scope/admission gaps remain explicit"],historical_reviewer_failure:packet.earlier_reviewer_failure,historical_review_interruption:packet.interrupted_source_review,original_payload_or_log_read:false};
 const raw=JSON.stringify(result,null,2)+"\n";if(capture)await capture("delta-result",raw);return result;
}catch(e){const raw=JSON.stringify({schema:"heptatorch.exp-six-unit-independent-delta-failure.v1",error:{name:e?.name??null,message:e?.message??String(e),stack:e?.stack??null},complete_checks:checks,complete_read_roster:reads,actual_execution:false},null,2)+"\n";if(capture)await capture("delta-failure",raw);throw e;}
}
