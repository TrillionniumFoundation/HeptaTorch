return async function review(IO,H,inputPin,reviewPin){
 let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error(m);},cache=new Map(),facts=new Map();
 const clean=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function read(p){
  need(p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&/^[0-9a-f]{64}$/.test(p.sha256),"complete pin");
  if(cache.has(p.path)){need(JSON.stringify(clean(facts.get(p.path)))===JSON.stringify(clean(p)),"one immutable identity per selected path");return cache.get(p.path);}
  const raw=await IO.read(p),id=H.identity(raw);
  need(typeof raw==="string"&&id.blob_sha===p.blob_sha&&id.bytes===p.bytes&&id.sha256===p.sha256,"complete whole bytes/sha256/Git identity "+p.path);
  cache.set(p.path,raw);facts.set(p.path,clean(p));return raw;
 }
 const inputRaw=await read(inputPin),I=JSON.parse(inputRaw);if(reviewPin)await read(reviewPin);
 need(I.schema==="heptatorch.main-f32-current86.pure-shrink.function-composition.input.v1","input schema");
 const helperRaw=await read(I.review_helpers);
 const A=Function(helperRaw+";return {parseCompleteHIA,completePythonDefinitions,exactJSON,exactCanonical,createPureShrinkModel,createPureShrinkScopeAudit,auditPureShrinkTyped};")();
 const eq=(a,b)=>A.exactCanonical(a)===A.exactCanonical(b),M=A.createPureShrinkModel(need),trace=A.createPureShrinkScopeAudit(M,need);
 const listed=[I.prerequisite_locator,I.export_manifest,I.program,I.review_helpers,I.derivation,...I.original_metadata,...I.original_materials.map(x=>x.pin),...I.original_endpoints.map(x=>x.pin),...I.guards,...I.source_units.flatMap(x=>x.physical),...I.functions.flatMap(x=>[x.before,x.after]),...Object.values(I.composed_proofs)];
 const roster=new Map();for(const p of listed){if(roster.has(p.path))need(eq(roster.get(p.path),clean(p)),"duplicate role pins agree");roster.set(p.path,clean(p));}
 const sorted=[...roster.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 need(eq(I.files.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),sorted),"complete exact role/file closure");
 need(I.files.length===63&&new Set(I.files.map(p=>p.path)).size===63,"exact small 63-file component");
 for(let at=0;at<I.files.length;at+=6){const q=await Promise.allSettled(I.files.slice(at,at+6).map(read));for(const r of q){need(r.status==="fulfilled","complete selected read");if(r.status!=="fulfilled")throw r.reason;}}
 const raw=p=>{need(cache.has(p.path),"whole body available");return cache.get(p.path);};
 const json=p=>A.exactJSON(raw(p));
 const role=name=>{const rows=I.original_materials.filter(r=>r.role===name);need(rows.length===1,"unique original role "+name);return rows[0].pin;};
 const endpoint=(variant,name,kind)=>{const rows=I.original_endpoints.filter(e=>e.variant===variant&&e.name===name&&e.kind===kind);need(rows.length===1,"unique original endpoint");return rows[0];};
 const meta=suffix=>{const rows=I.original_metadata.filter(p=>p.path.endsWith(suffix));need(rows.length===1,"unique original metadata");return rows[0];};
 const Sbase="tools/current_runtime/ordinary_f32_capacity_unit16_shrink_r46_v1/",Pbase="tools/current_runtime/ordinary_f32_capacity_pure_shared_forward_r46_v1/";
 const SI=json(meta("unit16_shrink_r46_v1/SOURCE_INDEX.json")),PI=json(meta("pure_shared_forward_r46_v1/SOURCE_INDEX.json")),SV=SI.variants["unit16-shrink"],PV=PI.variants.pure;
 const HELPER="capacity_f32_elu_celu_gelu_forward_r46_v1",SHRINK="native_f32_shrink",OTHER=["native_gelu_onednn_forward","native_gelu_onednn_minimax_coefficient","native_rrelu_rng_refresh"],names=[HELPER,SHRINK,...OTHER];
 need(eq(I.functions.map(f=>f.name),names)&&eq(Object.keys(SV.changed).sort(),[HELPER,SHRINK].sort())&&eq(Object.keys(PV.changed).sort(),[HELPER,...OTHER].sort()),"exact five targets and original overlap");
 need(eq(SI.limits,PI.limits)&&Object.keys(SI.limits).length===14&&SI.limits.objects===64&&SI.limits.image_bytes===16777216,"all original 14 limits preserved");
 need(eq(SV.added,{})&&eq(PV.added,{})&&eq(SV.removed_imports,{})&&eq(PV.removed_imports,{}),"no added functions or import removals");
 for(const [variant,V,base]of [["unit16-shrink",SV,Sbase],["pure",PV,Pbase]]){
  for(const [name,e]of Object.entries(V.changed))for(const kind of ["before","after"]){const q=endpoint(variant,name,kind);need(q.owner===e.owner&&q.pin.path===base+e[kind].path&&q.pin.bytes===e[kind].bytes&&q.pin.sha256===e[kind].sha256,"whole original endpoint bound to original SOURCE_INDEX");}
  for(const key of ["effect_proof","scope","transform","patch",...(variant==="unit16-shrink"?["scope_trace","symbolic"]:[])]){const p=role(variant+"/"+key),e=V[key];need(p.path===base+e.path&&p.bytes===e.bytes&&p.sha256===e.sha256,"complete original proof/module/scope binding");}
 }
 const loc=json(I.prerequisite_locator),ex=json(I.export_manifest);
 need(eq(loc.fixed_main,I.fixed_main),"fixed main locator context retained");
 for(const e of I.original_endpoints){need(loc.function_files.some(q=>q.variant===e.variant&&q.name===e.name&&q.kind===e.kind&&eq(clean(q.pin||q),e.pin))||loc.function_files.some(q=>q.variant===e.variant&&q.name===e.name&&q.kind===e.kind&&q.blob_sha===e.pin.blob_sha&&q.bytes===e.pin.bytes&&q.sha256===e.pin.sha256),"fixed locator endpoint present");}
 const units={},defs={},owners={};
 for(const u of I.source_units){
  need(!Object.hasOwn(units,u.name),"one selected complete unit");const body=u.physical.map(raw).join(""),id=H.identity(body);
  need(eq(id,u.identity),"selected complete whole unit identity "+u.name);
  const p=A.parseCompleteHIA(body,true);units[u.name]={source:u,raw:body,p};
  for(const n of p.order){need(!Object.hasOwn(defs,n),"selected owners unique");defs[n]=p.definitions[n];owners[n]=u.name;}
  if(["scan3920v1_03","scan3920v1_27"].includes(u.name)){const q=ex.domains.parent82[u.source_path];need(eq({blob_sha:q.original.blob_sha,bytes:q.original.bytes,sha256:q.original.sha256},u.identity),"source export binds whole selected scope carrier");need(eq(q.parts.map(x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256})),u.physical.map(x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256}))),"all exact physical part identities");}
  else {const q=loc.units.find(q=>q.name===u.name);need(q&&eq(q.identity,u.identity)&&eq(q.physical.map(clean),u.physical),"selected locator binds complete unit");}
 }
 need(eq(Object.keys(units).sort(),["scan3920v1_03","scan3920v1_16","scan3920v1_20","scan3920v1_27","silu_inplace_f32_forward_v1"].sort()),"exact five selected whole carriers; not full 64 units");
 for(const p of I.guards){const name=p.path.split("/").at(-1).slice(0,-6),body=raw(p);if(Object.hasOwn(defs,name))need(defs[name]===body,"complete guard repeated carrier bytes agree");defs[name]=body;}
 const before={},after={},functionMetrics=[];
 function metric(body){return {bytes:H.identity(body).bytes,blocks:(body.match(/^block /gm)||[]).length,instructions:body.split(" = ").length-1,calls:body.split(" = call(").length-1};}
 for(const f of I.functions){
  before[f.name]=raw(f.before);after[f.name]=raw(f.after);
  need(defs[f.name]===before[f.name]&&owners[f.name]===f.owner,"complete current selected function preimage and owner");
  need(before[f.name].split("\n")[0]===after[f.name].split("\n")[0],"complete function ABI header unchanged");
  const variant=f.name===SHRINK||f.name===HELPER?"unit16-shrink":"pure";
  need(raw(endpoint(variant,f.name,"before").pin)===before[f.name],"complete original function preimage alias");
  if(f.name!==HELPER)need(raw(endpoint(variant,f.name,"after").pin)===after[f.name],"four non-overlap original after bodies unchanged");
  functionMetrics.push({name:f.name,owner:f.owner,before:f.before,after:f.after,source_counts_before:metric(before[f.name]),source_counts_after:metric(after[f.name])});
 }
 need(raw(endpoint("pure",HELPER,"before").pin)===before[HELPER],"both complete helper before endpoints identical");
 const D=json(I.derivation);
 need(D.schema==="heptatorch.main-f32-current86.pure-shrink.complete-function-derivation.v1"&&eq(D.program,I.program)&&eq(D.review_helpers,I.review_helpers),"whole derivation program binding");
 need(eq(D.whole_functions.map(f=>f.name),names),"whole derivation exact target order");
 for(const d of D.whole_functions){const f=I.functions.find(f=>f.name===d.name);need(eq(d.before,f.before)&&eq(d.after,f.after)&&d.owner===f.owner&&d.complete_before===before[d.name]&&d.complete_after===after[d.name],"complete derivation full before/after bytes");}
 need(eq(D.source_delta,I.expected_function_delta)&&eq(D.original_limits,SI.limits)&&eq(D.future_parent,I.required_future_parent),"derivation limits/delta/parent binding");
 const originalPure=json(role("pure/effect_proof")),pureResults={};
 for(const name of [HELPER,...OTHER]){const r=M.transformFunction(before[name]);need(r.after===raw(endpoint("pure",name,"after").pin),"entire original pure transform output");need(eq(r.proof,originalPure[name]),"entire original pure effect record");pureResults[name]=r;}
 const shrinkHelper=raw(endpoint("unit16-shrink",HELPER,"after").pin),shrinkEntry=raw(endpoint("unit16-shrink",SHRINK,"after").pin);
 const originalShrink=json(role("unit16-shrink/effect_proof")),replayedShrink=M.verifyShrink(before[HELPER],before[SHRINK],shrinkHelper,shrinkEntry);
 need(eq(replayedShrink,originalShrink),"whole original Shrink effect proof exact");
 need(raw(role("unit16-shrink/symbolic")).startsWith(raw(role("pure/transform"))),"original complete pure model prefix in original Shrink symbolic module");
 function block(text,name){const r=M.splitFunction(text).rows.filter(r=>r.name===name);need(r.length===1,"unique complete composition block");return r[0].lines.join("\n")+"\n";}
 const blockName="cap_gelu_convert",oldBlock=block(before[HELPER],blockName),newBlock=block(pureResults[HELPER].after,blockName);
 need(before[HELPER].split(oldBlock).length===2&&before[HELPER].replace(oldBlock,newBlock)===pureResults[HELPER].after,"pure helper is exactly one whole block change");
 const removed="  gelu_convert_alpha:u64 = bit.or(gelu_convert_raw,gelu_convert_zero)\n";
 need(oldBlock.split(removed).length===2&&newBlock===oldBlock.replace(removed,"").replace(",gelu_convert_alpha,gelu_convert_zero)\n",",gelu_convert_raw,gelu_convert_zero)\n"),"exact original pure value identity/jump projection");
 need(pureResults[HELPER].changes.length===2&&pureResults[HELPER].changes.every(x=>x.block===blockName),"only original two pure delta records at overlap");
 need(shrinkHelper.split(oldBlock).length===2,"complete old GELU block remains in Shrink extension");
 const combined=shrinkHelper.replace(oldBlock,newBlock);
 need(combined===after[HELPER]&&combined.split(newBlock).length===2&&combined.replace(newBlock,oldBlock)===shrinkHelper,"entire composed helper and inverse exact");
 need(D.shared_helper.complete_shrink_after===shrinkHelper&&D.shared_helper.complete_pure_after===pureResults[HELPER].after&&eq(D.shared_helper.complete_overlap_block,{before:oldBlock,after:newBlock}),"derivation complete original helper variants and overlap");
 const pureOnShrink=M.verifyPair(shrinkHelper,combined),combinedShrink=M.verifyShrink(before[HELPER],before[SHRINK],combined,shrinkEntry);
 need(eq(pureOnShrink,json(I.composed_proofs.ComposedPureProofRaw)),"complete combined 19-block pure proof");
 need(eq(combinedShrink,json(I.composed_proofs.ComposedShrinkProofRaw)),"complete combined Shrink proof");
 need(eq({...combinedShrink,complete_helper_after:shrinkHelper},originalShrink),"all original 60-checkpoint proof fields preserved except explicit helper body");
 const oldRows=M.splitFunction(before[HELPER]),extendedRows=M.splitFunction(shrinkHelper),pureRows=M.splitFunction(pureResults[HELPER].after),oldMap=new Map(oldRows.rows.map(r=>[r.name,r])),pureMap=new Map(pureRows.rows.map(r=>[r.name,r]));
 const changedOld=[],added=[];
 for(const r of extendedRows.rows){if(!oldMap.has(r.name))added.push(r.name);else if(!eq(r,oldMap.get(r.name)))changedOld.push(r.name);}
 need(eq(changedOld,["cap_layout","cap_element"])&&eq(added,["cap_normal_layout","cap_shrink_layout","cap_normal_math","cap_shrink_math","cap_store"]),"original Shrink extension touches only two old blocks plus five new blocks");
 const reverseOrder=extendedRows.header+"\n"+extendedRows.rows.map(r=>{const q=oldMap.has(r.name)&&!changedOld.includes(r.name)?pureMap.get(r.name):r;need(!!q,"complete reverse-order block");return q.lines.join("\n")+"\n";}).join("")+"end\n";
 need(reverseOrder===combined,"independent complete reverse composition order identical");
 const reverseProof=M.verifyShrink(pureResults[HELPER].after,before[SHRINK],reverseOrder,shrinkEntry);
 need(eq(reverseProof,json(I.composed_proofs.ReverseOrderProofRaw)),"complete opposite-order effect proof");
 const projections=[],typed=[];
 for(const unit of ["scan3920v1_16","scan3920v1_20"]){
  const u=units[unit],selected=I.functions.filter(f=>f.owner===unit);let body=u.raw;
  for(const f of selected){need(body.split(before[f.name]).length===2,"unique complete selected unit preimage");body=body.replace(before[f.name],after[f.name]);}
  let inverse=body;for(const f of selected.slice().reverse()){need(inverse.split(after[f.name]).length===2,"unique complete selected unit after body");inverse=inverse.replace(after[f.name],before[f.name]);}
  need(inverse===u.raw,"whole selected unit inverse exact");
  const p=A.parseCompleteHIA(body,true);
  need(eq(p.order,u.p.order)&&eq(p.exports,u.p.exports)&&eq(p.imports,u.p.imports)&&eq(p.signatures,u.p.signatures),"whole selected signatures/imports/export order preserved");
  for(const n of p.order)need(p.definitions[n]===(after[n]||u.p.definitions[n]),"all other selected unit bodies byte equal");
  const external=q=>Object.values(q.callSites).flat().filter(n=>Object.hasOwn(q.imports,n)).length;
  const projection={unit,before:u.p.stats,after:p.stats,external_before:external(u.p),external_after:external(p),after_identity:H.identity(body),all_original_signatures_exports_imports_equal:true};
  need(eq(projection,I.expected_local_projections.find(x=>x.unit===unit)),"complete local physical unit projection identity/counts");
  projections.push(projection);
  typed.push({unit,before:A.auditPureShrinkTyped(u.p,selected.map(f=>f.name),M,need),after:A.auditPureShrinkTyped(p,selected.map(f=>f.name),M,need)});
 }
 const delta={source_bytes:0,blocks:0,instructions:0,calls:0};
 for(const row of functionMetrics){const b=row.source_counts_before,a=row.source_counts_after;delta.source_bytes+=a.bytes-b.bytes;for(const k of ["blocks","instructions","calls"])delta[k]+=a[k]-b[k];}
 need(eq(delta,I.expected_function_delta),"exact combined function source deltas");
 const shrinkScope=json(role("unit16-shrink/scope")),pureScope=json(role("pure/scope")),scopeExpected={...shrinkScope.functions,...pureScope.validation_functions};
 for(const [name,row]of Object.entries(pureScope.functions)){if(scopeExpected[name])need(eq(scopeExpected[name],row.whole),"original scope overlapping pins agree");scopeExpected[name]=row.whole;}
 need(Object.keys(scopeExpected).length===34,"exact 34 complete scope functions");
 for(const [name,p]of Object.entries(scopeExpected)){need(Object.hasOwn(defs,name),"whole selected scope function present");const id=H.identity(defs[name]);need(id.bytes===p.bytes&&id.sha256===p.sha256,"whole original scope function identity "+name);}
 const callers={};for(const u of Object.values(units))for(const n of u.p.order)for(const t of u.p.calls[n]){(callers[t]??=new Set()).add(n);}
 const callerComparisons=[];
 for(const [name,row]of Object.entries(pureScope.functions)){
  const actual=[...(callers[name]||[])].sort();need(owners[name]===row.owner&&eq(actual,row.callers.slice().sort()),"bounded selected-carrier caller/owner matches historical complete record");
  if(pureScope.closed_reverse_callers&&!pureScope.roots.includes(name))need(actual.every(n=>Object.hasOwn(pureScope.functions,n)),"original closed reverse caller names");
  callerComparisons.push({name,owner:owners[name],selected_five_units_callers:actual,original_complete_scope_callers:row.callers,all_current_64_units_scanned:false});
 }
 const scopePaths={},entries={native_f32_shrink:"native_parameterized_threshold_unary",native_parameterized_elu:"softplus_previous_parameterized_unary",native_f32_celu:"gelu_previous_parameterized_unary",native_f32_gelu:"rrelu_previous_parameterized_unary"};
 for(const [target,caller]of Object.entries(entries)){
  need(eq([...(callers[target]||[])].sort(),[caller])&&shrinkScope.paths[target].only_actual_caller===caller&&shrinkScope.paths[target].real_valid_f32_success_required,"original selected entry/guard scope");
  const paths=trace.traces(defs[caller],target,true);need(eq(paths,shrinkScope.paths[target].all_success_paths),"complete original guarded symbolic entry traces");
  if(target===SHRINK)need(eq([...new Set(paths.map(p=>p.arguments[2][1]))].sort(),[0n,1n]),"only original guarded Shrink input kinds");
  scopePaths[target]={caller,success_paths:paths.length};
 }
 for(const [name,kind]of [["native_parameterized_elu",66n],["native_f32_celu",79n],["native_f32_gelu",80n]]){
  const paths=trace.traces(defs[name],HELPER,false);need(paths.every(p=>eq(p.arguments.at(-1),["u64",kind]))&&eq(paths,shrinkScope.paths[name].helper_paths),"complete original helper-kind scope traces");
  scopePaths[name].helper_paths=paths.length;scopePaths[name].helper_kind=Number(kind);
 }
 need(eq([...callers[HELPER]].sort(),shrinkScope.complete_helper_callers)&&eq([...callers[SHRINK]].sort(),shrinkScope.complete_shrink_callers),"original scoped helper/Shrink callers in selected whole carriers");
 need(defs.valid.includes('{"value":4}')&&defs.valid_f32.includes('"function":"tensor_dtype"')&&defs.valid_f32.includes('{"value":0}'),"original whole F32/rank guards retained");
 for(const [n,g]of Object.entries(pureScope.gates)){
  need(pureScope.roots.includes(n),"original pure root gate");
  if(g.dispatcher)need(defs[g.dispatcher.name].includes('"function":"valid_f32"'),"original pure dispatcher calls real F32 gate");
  else need(n==="native_f32_rrelu"&&defs[n].includes('"function":"valid_f32"'),"original RReLU real F32 gate");
 }
 const py=raw(I.program),pydefs=A.completePythonDefinitions(py),cs=pydefs.find(x=>x.name==="compose_functions"),ws=pydefs.find(x=>x.name==="whole_block");
 need(pydefs.length===2&&cs&&ws,"whole two-function Python composition module");
 const args=/^def compose_functions\(([\s\S]*?)\):/.exec(cs.body)[1].split(",").map(x=>x.trim());
 need(eq(args,["builder","old","owners","shrink_namespace","shrink_index","shrink_rebuild","shrink_transform","symbolic","pure_namespace","pure_index","pure_rebuild","pure_transform"]),"exact twelve-argument composition API");
 const required=[
 'S.verify_scope(shrink_namespace, SV, old, owners, builder, G, X)',
 'P.verify_scope(pure_namespace, PV, old, owners, builder)',
 'builder.LIMITS == shrink_index["limits"] == pure_index["limits"]',
 'assert len(builder.LIMITS) == 14',
 'X.transform(helper_before, shrink_before, G)',
 'T.transform_function(originals[name].decode())',
 'T.verify_pair(shrink_helper, combined_helper)',
 'X.verify(helper_before, shrink_before,',
 'pure_after[HELPER], shrink_before, G)',
 'for mapping, definitions in ((before_callers, old["definitions"]),',
 'assert after_callers[HELPER] == before_callers[HELPER] | {SHRINK}',
 'return result, {'];
 for(const s of required)need(cs.body.includes(s),"complete production API invokes original scope/effect/transform gate "+s);
 need(!/\.(?:parent|prepare_variant|cold|main)\(/.test(cs.body)&&!/\b(?:exec|eval|subprocess|compile)\(/.test(cs.body),"component does not execute historical hardcoded pipelines or processes");
 need(py.includes("if sys.flags.optimize:")&&py.includes('raise RuntimeError("Python assertions must remain enabled")'),"Python assertions remain required");
 need(I.required_future_parent.final_program_pin===null&&I.required_future_parent.final_input_pin===null&&I.required_future_parent.final_READY_pin===null,"final Gather/Concat parent remains explicitly unbound");
 need(Object.values(I.limitations).every(v=>v===false),"no execution/qualification/savings transfer");
 const rows=[...facts.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 return {schema:"heptatorch.main-f32-current86.pure-shrink.function-composition.review.v1",
  status:"PASS_COMPLETE_FUNCTION_COMPOSITION_SOURCE_ONLY_PARENT_PENDING",input:clean(inputPin),complete_derivation:I.derivation,review_program:reviewPin?clean(reviewPin):null,
  checks,complete_whole_files:rows.length,complete_whole_bytes:rows.reduce((s,p)=>s+p.bytes,0),complete_files:rows,
  exact_five_functions:functionMetrics,combined_function_source_delta:delta,
  original_effects:{pure_functions:4,pure_blocks:22,existing_private_kinds:[66,79,80],existing_helper_block_checkpoints:42,original_shrink_kinds:[0,1],new_private_shrink_kinds:[67,68],shrink_block_checkpoints:18,all_fixed_proof_values_replayed_losslessly:true},
  composition:{whole_shared_before:clean(I.functions[0].before),whole_combined_after:clean(I.functions[0].after),pure_overlap_block:blockName,original_complete_block_before:oldBlock,original_complete_block_after:newBlock,shrink_changed_original_blocks:changedOld,shrink_new_blocks:added,composed_helper_blocks:19,complete_composition_orders_equal:true,complete_19_block_opaque_effects_and_terminators_equal:true,full_original_60_checkpoint_proof_projection_equal:true,proofs:I.composed_proofs},
  finite_scope:{complete_original_functions:34,complete_whole_carriers:I.source_units.map(u=>({name:u.name,identity:u.identity,physical:u.physical})),original_guard_and_entry_traces:scopePaths,bounded_caller_comparisons:callerComparisons,all_64_current_parent_units_scanned:false,future_original_complete_scope_gate_required:true},
  local_physical_projections:projections,whole_selected_function_typing:typed,
  production_component:{pin:I.program,api:"compose_functions(builder, old, owners, shrink_namespace, shrink_index, shrink_rebuild, shrink_transform, symbolic, pure_namespace, pure_index, pure_rebuild, pure_transform)",returns:"(five complete byte bodies, complete original/composed proof records)",same_complete_prestate_for_both_original_scope_gates:true,all_original_14_limits:SI.limits,no_hardcoded_original_4374_pipeline:true,Python_executed:false},
  required_future_parent:I.required_future_parent,
  qualification:{function_composition_SOURCE_only:true,whole_parent_SOURCE_materialized:false,all_64_parent_units_verified:false,aggregate_rebuilt:false,Python_compiler_linker_native_Torch_executed:false,new_test_cases:false,protocol_or_memory_tests:false,historical_image_savings_added:false,native_image_size_inferred:false,source_capacity_or_numerical_qualification:false},
  notes:["The five selected whole carriers support the finite body, ABI, guard and historical scope comparisons. They do not establish absence of additional callers in an unbound final parent.","Only the function component is prepared. The final Gather/Concat parent, complete original SOURCE readers, all 64 units and both physical builder gates must still be bound and run before materialization.","Original capsule image observations remain historical metadata and are not added or transferred to this composition."]};
};