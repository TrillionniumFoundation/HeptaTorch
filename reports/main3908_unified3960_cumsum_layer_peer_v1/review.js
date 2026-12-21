"use strict";
function reviewUnified3960CumsumLayer(I,R,U,G) {
 const checks=[],J=x=>JSON.stringify(x),keys=["blob_sha","bytes","sha256"];
 function need(x,m){if(!x)throw Error(m);checks.push(m);}
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),same=(a,b)=>a&&b&&keys.every(k=>a[k]===b[k]);
 const valid=p=>p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256);
 const by=Object.fromEntries(I.inputs.map(p=>[p.role,p]));
 need(I.schema==="heptatorch.unified3960.cumsum-layer-peer-input.v1"&&I.inputs.length===27&&Object.keys(by).length===27,"complete fixed peer input27");
 for(const p of I.inputs)need(typeof R[p.role]==="string"&&same(id(R[p.role]),p),"whole source identity "+p.role);
 const A=JSON.parse(R.aux_input),MF=JSON.parse(R.aux_manifest),Q=JSON.parse(R.function_patch),CP=JSON.parse(R.aux_old_checkpoint),AM=JSON.parse(R.aux_complete_original_aggregate_manifest),MM=JSON.parse(R.aux_original_complete_model_manifest);
 for(const [field,role] of [["layer","aux_source"],["patch","function_patch"],["patch_binding_program","patch_binding_program"],["complete_result_manifest","aux_manifest"],["old_checkpoint","aux_old_checkpoint"],["protected_f64_complete37","f64_candidates"],["protected_typed_complete_unit_inverse","typed_unit_derivation"],["original_complete_model_manifest","aux_original_complete_model_manifest"],["complete_original_aggregate_manifest","aux_complete_original_aggregate_manifest"],["complete_return_recipe","aux_complete_return_recipe"]])need(same(A[field],by[role]),"actual input pin join "+field);
 need(MF.schema==="heptatorch.complete-source-output.parts.v1"&&MF.encoding==="utf-8"&&MF.parts.length===4&&MF.part_limit===750000&&MF.logical_aggregate_created===false,"four complete bounded proof pieces");
 let off=0;const parts=[];
 for(let i=0;i<4;i++){const p=MF.parts[i],raw=R["aux_proof_part_"+i];need(p.ordinal===i&&p.offset===off&&p.bytes<=750000&&same(p,by["aux_proof_part_"+i])&&same(id(raw),p),"proof piece identity/order "+i);off+=U.utf8(raw).length;parts.push(raw);}
 const proofRaw=parts.join("");need(off===2501728&&same(id(proofRaw),MF.complete_identity),"complete proof EOF/hash");
 const P=JSON.parse(proofRaw),F=P.complete_forward_proof,B=P.complete_reverse_proof;
 need(P.schema==="heptatorch.unified-training.cumsum-layer.v1"&&P.status==="PASS_COMPLETE_FUNCTION_COMPOSITION_SOURCE_ONLY","actual merge proof schema/status");
 need(same(P.patch,by.function_patch)&&same(CP.cumsum_patch,by.function_patch),"patch checkpoint/proof join");
 need(P.actual_native===false&&P.actual_Torch===false&&P.full_graph_qualified===false&&A.all_actual_qualifications===false&&A.complete_new_layout_pending===true,"all actual/fullgraph qualification remains pending");
 need(same(CP.model,by.aux_original_complete_model_manifest)&&same(CP.source_parts,by.aux_complete_original_aggregate_manifest)&&CP.source.core_functions===3956&&same(CP.source.identity,AM.logical_output),"complete old3956 checkpoint manifests");
 need(AM.whole_GET_permitted===false&&AM.aggregate_created===false&&MM.aggregate_created===false&&MM.old_pure_SOURCE_scope_still_UNKNOWN===true,"old logical aggregates not fetched and UNKNOWN retained");
 function checkManifest(rows,whole,n,label){need(rows.length===n,label+" part count");let at=0;for(let i=0;i<n;i++){const p=rows[i];need(valid(p)&&p.ordinal===i&&p.offset===at&&p.bytes<=750000,label+" contiguous pin "+i);at+=p.bytes;}need(at===whole.bytes,label+" complete metadata EOF");}
 checkManifest(AM.ordered_parts,AM.logical_output,18,"old source");
 checkManifest(MM.parts,MM.compact_identity,15,"old model");
 const replaced=Q.replacements.map(x=>x.name),added=Q.additions.map(x=>x.name);
 need(J(replaced)===J(["partial_apply_node","partial_check_node","u1524_rankn_i64_cumsum_tensor"])&&J(added)===J(["cumsumad_f32_v1_make","cumsumad_f32_v1_check","cumsumad_f32_v1_back","cumsumad_f32_v1_getw"]),"exact three replacements/four additions");
 need(P.complete_input_function_order.length===3956&&new Set(P.complete_input_function_order).size===3956,"unique complete parent function order");
 need(P.complete_output_function_order.length===3960&&new Set(P.complete_output_function_order).size===3960&&J(P.complete_output_function_order)===J(P.complete_input_function_order.concat(added)),"child order preserves parent and appends four helpers");
 need(replaced.every(n=>P.complete_input_function_order.includes(n))&&added.every(n=>!P.complete_input_function_order.includes(n)),"original membership boundary");
 need(F.direction==="forward"&&F.input_definitions===3956&&F.output_definitions===3960&&J(F.replaced)===J(replaced)&&J(F.added)===J(added)&&J(F.removed)==="[]","full forward mutation population");
 need(B.direction==="reverse"&&B.input_definitions===3960&&B.output_definitions===3956&&J(B.replaced)===J(replaced)&&J(B.removed)===J(added)&&J(B.added)==="[]","full inverse mutation population");
 const expected=P.complete_input_function_order.filter(n=>!replaced.includes(n));
 need(F.complete_preserved_bodies.length===3953&&B.complete_preserved_bodies.length===3953&&J(F.complete_preserved_bodies.map(x=>x.name))===J(expected)&&J(B.complete_preserved_bodies.map(x=>x.name))===J(expected),"entire unaffected ordered identity catalogs");
 for(let i=0;i<3953;i++){const a=F.complete_preserved_bodies[i],b=B.complete_preserved_bodies[i];need(a.name===expected[i]&&b.name===a.name&&valid(a.identity)&&same(a.identity,b.identity)&&J(Object.keys(a).sort())===J(["identity","name"]),"recorded forward/inverse identity "+a.name);}
 for(const f of [F,B])need(f.all_unlisted_bodies_byte_equal===true&&f.full_graph_or_native_admission===false&&same(f.patch_identity,by.function_patch)&&J(f.protected_functions)===J(Q.protected_functions),"complete bound proof flags "+f.direction);
 need(same(P.complete_forward_return_identity,A.complete_forward_return_identity)&&same(P.complete_reverse_return_identity,A.complete_reverse_return_identity)&&A.original_returns_captured_before_inverse_and_equality===true&&P.all_complete_map_returns_reconstructable===true,"recorded complete original return identities/capture order");
 const TU={...U,identity:id},T=new Function(R.source_tools+";return createStateCopySourceTools;")()(TU);
 const prefix="hia-asm.v1 hepta.hia.program.v8 one\n",one=raw=>T.parse(prefix+raw,false).rows;
 const units={};for(const role of ["unit43","unit44","unit45"])units[by[role].blob_sha]={raw:R[role],parsed:T.parse(R[role],true)};
 const rows=[],edits=[];
 need(P.complete_seven_function_delta.length===7,"seven complete actual delta rows");
 for(let i=0;i<7;i++){
  const d=P.complete_seven_function_delta[i],rep=i<3,p=rep?Q.replacements[i]:Q.additions[i-3],raw=rep?p.merged_after:p.complete_body;
  need(d.name===p.name&&d.kind===(rep?"replacement":"addition")&&d.complete_after===raw&&R["after_"+p.name]===raw&&same(id(raw),d.after_identity)&&same(d.after_identity,rep?p.after_identity:p.identity),"whole actual merged afterimage "+p.name);
  const parsed=one(raw);need(parsed.length===1&&parsed[0].name===p.name,"one whole parsed function "+p.name);
  const row={...parsed[0],source_unit:rep?units[p.source_unit_pin.blob_sha].parsed.name:null,body_source:"component"};
  need(J(row)===J(d.complete_model_row)&&J(row.ABI)===J(p.ABI),"complete parser model and ABI "+p.name);
  if(rep){const s=units[p.source_unit_pin.blob_sha];
   need(s&&same(id(s.raw),p.source_unit_pin)&&s.raw.slice(p.byte_offset,p.byte_end)===p.unified_before,"original full unit range "+p.name);
   need(p.common_ancestor===p.cumsum_before&&p.cumsum_before===p.unified_before&&d.complete_before===p.unified_before&&p.cumsum_after===p.merged_after&&same(id(d.complete_before),d.before_identity),"whole three-way parent equality "+p.name);
   const e=d.exact_edit;
   need(J(e)===J(p.complete_exact_edit)&&e.offset===e.prefix.length&&e.prefix+e.before+e.suffix===d.complete_before&&e.prefix+e.after+e.suffix===d.complete_after,"exact complete forward/inverse edit "+p.name);
   const before=one(d.complete_before);need(before.length===1&&J(before[0].ABI)===J(row.ABI),"unchanged original function ABI "+p.name);
   edits.push({name:p.name,before:d.before_identity,after:d.after_identity,complete_prefix_bytes:U.utf8(e.prefix).length,complete_suffix_bytes:U.utf8(e.suffix).length,whole_forward_inverse:true});
  }else need(same(id(raw),p.source_pin)&&same(id(raw),by["after_"+p.name]),"complete helper source provenance "+p.name);
  rows.push(row);
 }
 const fp="hia-asm.v1 hepta.hia.program.v8 protected\n",fr=T.parse(fp+R.f64_candidates,false),fo=T.parse(fp+R.f64_before,false),td=JSON.parse(R.typed_unit_derivation);
 need(fr.rows.length===37&&fo.rows.length===21&&td.units.length===1,"whole protected source component populations");
 const traw=td.units[0].complete_after,tp=T.parse(traw,true),trow=tp.rows.find(x=>x.name==="optimizer_state60202_command"&&!x.external);
 need(trow&&same(id(traw),td.units[0].after),"whole typed60202 after-unit");
 const protectedBodies={},oldBodies={};
 for(const row of fr.rows)protectedBodies[row.name]=(fp+R.f64_candidates).slice(row.offset,row.end);
 for(const row of fo.rows)oldBodies[row.name]=(fp+R.f64_before).slice(row.offset,row.end);
 protectedBodies.optimizer_state60202_command=traw.slice(trow.offset,trow.end);
 need(Q.protected_functions.length===38&&new Set(Q.protected_functions.map(x=>x.name)).size===38&&Object.keys(protectedBodies).length===38,"all38 protected complete source bodies");
 const preserved=Object.fromEntries(F.complete_preserved_bodies.map(x=>[x.name,x]));
 for(const p of Q.protected_functions)need(Object.hasOwn(protectedBodies,p.name)&&same(id(protectedBodies[p.name]),p.identity)&&same(preserved[p.name]?.identity,p.identity),"whole protected source joins merge proof "+p.name);
 function block(body,name){const m=new RegExp("^block "+name+"\\([^\\n]*\\)\\n[\\s\\S]*?(?=^block |^end\\n)","m").exec(body);if(!m)throw Error("missing complete block "+name);return m[0];}
 for(const name of ["linear_f64_choose","linear_f64_check"])need(block(oldBodies.f64ad_chain_check,name)===block(protectedBodies.f64ad_chain_check,name),"complete63291 Linear chain retained "+name);
 need(oldBodies.f64ad_node_valid.replace(/^fn f64ad_node_valid\(/,"fn f64leafviewad_previous_node_valid_v1(")===protectedBodies.f64leafviewad_previous_node_valid_v1,"whole63291 validator preserved by exact alias");
 const ABIs=Object.fromEntries(Q.complete_call_ABIs.map(x=>[x.name,x.ABI])),calls=rows.flatMap(x=>x.calls),distinct=[...new Set(calls)];
 need(calls.length===79&&distinct.length===32&&Object.keys(ABIs).length===32&&distinct.every(n=>Object.hasOwn(ABIs,n)),"all79 call sites and32 declared ABI names");
 for(const p of Q.complete_call_ABIs){const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (entry\([^)]*\)|external\(\))\n$/.exec(p.complete_declaration);const abi=m?{parameters:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(",").sort():[]}:null;need(m&&m[0].length===p.complete_declaration.length&&m[1]===p.name&&(m[5]==="external()")===p.external&&J(abi)===J(p.ABI),"complete preserved callee declaration ABI "+p.name);}
 for(const row of rows)if(Object.hasOwn(ABIs,row.name))need(J(ABIs[row.name])===J(row.ABI),"new local ABI matches caller declarations "+row.name);
 const S=R.aux_source,manual=[];
 function evidence(name,fragments){const f=[];for(const text of fragments){const offset=S.indexOf(text);need(offset>=0,"actual merge source guard "+name+"/"+f.length);f.push({offset,text});}manual.push({name,fragments:f});}
 evidence("complete parent model and body identity",['D.aggregate_order.length===3956&&Object.keys(D.model).length===3956','same(U.identity(raw),r.identity)','Merge.bindPatch(patchRaw,patchPin),forward=bound.apply(original)']);
 const forward=S.indexOf('capture("complete_forward_return",forwardRaw)'),reverse=S.indexOf('bound.reverse(forward.functions)'),captured=S.indexOf('capture("complete_reverse_return",reverseRaw)'),equal=S.indexOf('JSON.stringify(reverse.functions)===JSON.stringify(original)');
 need(forward>=0&&forward<reverse&&reverse<captured&&captured<equal,"full original forward/reverse captured before comparison");
 evidence("preserved component/model data and seven-row append",['const NextR={...R,complete_changes:R.complete_changes.slice(),complete_new_functions:R.complete_new_functions.slice()}','const M={...D.model},delta=[]','source_unit:M[r.name].source_unit,body_source:"component"','source_unit:null,body_source:"component"','const order=D.aggregate_order.concat(P.additions.map(x=>x.name))','NextR.complete_changes.length===24&&NextR.complete_new_functions.length===20']);
 evidence("protected actual bytes and explicit SOURCE boundary",['forward.functions[p.name]===original[p.name]&&same(U.identity(forward.functions[p.name]),p.identity)','actual_native:false,actual_Torch:false,full_graph_qualified:false','const NextD={...D,model:M,aggregate_order:order']);
 for(const s of ['same(U.identity(parentAggregate),aggregatePin)','same(U.identity(patchRaw),patchPin)','same(U.identity(proofRaw),proofPin)','parsed.rows.length===3956','functions[r.name]===r.unified_before','functions[r.name]=r.merged_after','functions[a.name]=a.complete_body','JSON.stringify(Object.keys(functions))===JSON.stringify(direction==="forward"?proof.complete_output_function_order:proof.complete_input_function_order)'])need(R.aux_complete_return_recipe.includes(s),"complete return recipe interface "+s);
 const b=Q.boundaries;
 need(b.opcode===193&&b.new_kind===63290&&b.tracked_F32_rank_min===0&&b.tracked_F32_rank_max===4&&b.first_order_only===true&&b.tracked_F64_remains_status7===true&&b.untracked_F32_F64_and_I64_paths_preserved===true&&b.original224_population_unchanged===true,"unchanged cumsum public behavior boundaries");
 need(b.strict_external_call_limit===32768&&b.main_external_calls===null&&b.probe_external_calls===null&&b.complete_64_graph_admitted===false&&b.unit_placement_applied===false,"strict full-image budgets and layout remain separately pending");
 for(const k of ["actual_native","actual_Torch","actual_compiler"])need(b[k]===false,"no transferred qualification "+k);
 return {schema:"heptatorch.unified3960.cumsum-layer-independent-source-peer.v1",status:"PASS_BOUNDED_NEW_MERGE_LAYER_SOURCE_REVIEW",reviewer_scope:{independent_of:"Aux5102 actual merge layer and saved complete proof",authored_previously:"seven cumsum HIA bodies and their binding program",whole_parent_functions_reloaded:false,full_3956_composer_rerun:false,full_14MB_returns_recomputed:false,recorded_full_return_identities_joined:true,actual_new_layer_executed:false,existing_3557_SSA_suite_reexecuted:false},complete_input_identities:I.inputs,complete_checks:checks,check_count:checks.length,complete_function_edits:edits,complete_seven_model_rows:rows,complete38_protected_identities:Q.protected_functions,recorded3953_preserved_catalog_identity:id(J(F.complete_preserved_bodies)+"\n"),complete_parent_order_identity:id(J(P.complete_input_function_order)+"\n"),complete_child_order_identity:id(J(P.complete_output_function_order)+"\n"),manual_source_evidence:manual,source_join:{proof:MF.complete_identity,patch:by.function_patch,old_checkpoint:by.aux_old_checkpoint,old_aggregate_manifest:by.aux_complete_original_aggregate_manifest,old_model_manifest:by.aux_original_complete_model_manifest,complete_forward_return:P.complete_forward_return_identity,complete_reverse_return:P.complete_reverse_return_identity},counts:{original:3956,after:3960,replacements:3,additions:4,unchanged_catalog_rows:3953,whole_protected_bodies:38,complete_call_sites:79,distinct_callees:32},actual_CPython:false,actual_native:false,actual_Torch:false,actual_image_or_stack:false,full_graph_qualification:false,followup:"Aux must complete actual64-unit placement, main/probe external-call and stack/ELF qualification; this report does not supply it."};
}
