function buildMain3692SevenEntryDraft(rawInputs, identity, P) {
  const INPUTS = {
    ordinary_plan:{blob:"3eacb8e322058168d34f61f0fc98145b55e41168",bytes:4326648,sha256:"01b2782d814378ba5c0f195e7ca0de2da74997539723770a4f1090c7ae18b4e0"},
    parent_audit:{blob:"04502dfcbf13853a912e7675ec9a250ec65c0b42",bytes:2399478,sha256:"dcbd8b6b52e90890c3a99673530d25d223fb8999d172823e4e07f39efe54e8c5"},
    supplement:{blob:"74464b8bf2decea42ad4f01f8b89482a8212aef7",bytes:51772,sha256:"5857271af61c10b6ce927f8890975a3d565b763dcc0f2f0b06d8d12e5dd63633"},
    guard_packet:{blob:"59811c36ec4a34c2fa2ebf9baf70c01a1f834674",bytes:319231,sha256:"7472113e67fff245fb11c9d2cb89804bab091390053e3f7a72e15db412678d1b"}
  };
  const MAIN={bytes:11877133,sha256:"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"};
  const DONOR={bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"};
  const ROOTS=["backward_command","ranknmmad3128_input","ranknmmad3128_backward","ranknf64suffix_preflight","ranknf64prefix_contains","gradient_assign","gradient_direct"];
  const checks=[], need=(ok,label)=>{if(!ok)throw Error("main3692 seven-entry draft: "+label);checks.push(label);};
  const eq=P.eq;
  need(rawInputs&&eq(Object.keys(rawInputs).sort(),Object.keys(INPUTS).sort()),"exact four original input fields");
  const parsed={};
  for(const [key,pin] of Object.entries(INPUTS)){
    need(typeof rawInputs[key]==="string"&&eq(identity(rawInputs[key]),{bytes:pin.bytes,sha256:pin.sha256}),"complete immutable input "+key);
    parsed[key]=JSON.parse(rawInputs[key]);
  }
  const plan=parsed.ordinary_plan, packet=parsed.parent_audit, audit=packet.complete_parent_audit, supplement=parsed.supplement, guard=parsed.guard_packet;
  need(eq(audit.main,MAIN)&&eq(audit.donor,DONOR)&&eq(audit.roots,ROOTS),"two exact whole parent identities and seven roots");
  need(audit.main_functions===3692&&audit.donor_functions===3435&&Object.keys(audit.complete_shared_differences).length===87,"complete original parent populations");
  need(plan.added_count===29&&plan.complete_additions.length===29&&plan.complete_function_rows.length===511,"unchanged original ordinary-only finite plan");
  need(eq(plan.changed_shared_in_donor_closure.slice().sort(),[
    "ranknmmad3128_leaf","ranknf64suffix_local","ranknf64prefix_leaf","ranknmmad3128_selected",
    "ranknf64double_inner_direct","ranknf64double_inner_held","ranknf64double_inner_node","ranknf64double_inner",
    "ranknmmad3128_input","ranknf64suffix_previous_ranknmmad3128_node","ranknf64suffix_matmul_held_body",
    "ranknmmad3128_node","ranknf64partial_retained_gate","private_tensor","rankn_descriptor_valid",
    "ranknf64prefix_previous_ranknf64suffix_chain","ranknmmad3128_any","ranknf64prefix_previous_ranknf64suffix_graph"
  ].sort()),"all eighteen changed shared worker dependencies explicitly named");
  const calls=body=>[...body.matchAll(/\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}/g)].map(m=>({callee:m[2],arity:m[1]?m[1].split(",").length:0,offset:m.index,complete:m[0]}));
  const declared=body=>/^fn (\w+)\(/.exec(body)?.[1];
  const one=body=>P.strictSource("hia-asm.v1 hepta.hia.program.v8 small_complete_function\n"+body);
  const shortPin=record=>({bytes:record.bytes,sha256:record.sha256});
  const sharedIdentical=new Set(audit.shared_identical);
  const originalByName={}, targetByName={}, provenance={};
  for(const row of plan.complete_function_rows){
    need(!Object.hasOwn(originalByName,row.donor)&&declared(row.complete_original_body)===row.donor,"unique whole donor body "+row.donor);
    need(eq(identity(row.complete_original_body),row.donor_identity)&&eq(row.donor_identity,shortPin(audit.donor_entry_closure[row.donor])),"exact whole donor parent pin "+row.donor);
    need(declared(row.complete_target_body)===row.target&&eq(identity(row.complete_target_body),row.target_identity),"complete target name and pin "+row.target);
    need(plan.complete_mapping[row.donor]===row.target,"fixed exact donor mapping "+row.donor);
    need(eq(one(row.complete_original_body).signatures[row.donor],row.ABI)&&eq(one(row.complete_target_body).signatures[row.target],row.ABI),"complete ABI preservation "+row.donor);
    if(row.mode!=="append_exact_donor_body_with_declaration_and_call_targets_renamed"){
      const mainRecord=audit.main_entry_closure[row.target]||audit.complete_shared_differences[row.target]?.main;
      if(mainRecord)need(eq(row.target_identity,shortPin(mainRecord)),"complete current-main target identity "+row.target);
      else need(row.donor===row.target&&sharedIdentical.has(row.target)&&row.complete_original_body===row.complete_target_body,"whole-parent identical source witness "+row.target);
    }
    if(Object.hasOwn(targetByName,row.target))need(targetByName[row.target]===row.complete_target_body,"same target has identical complete source "+row.target);
    originalByName[row.donor]=row.complete_original_body;targetByName[row.target]=row.complete_target_body;
    provenance[row.donor]={target:row.target,mode:row.mode,original:row.donor_identity,derived:row.target_identity,ABI:row.ABI,
      main_body_overwritten:false,semantic_equivalence_claimed:row.donor_identity.sha256===row.target_identity.sha256};
  }
  for(const [name,row] of Object.entries(packet.complete_changed_shared_bodies)){
    need(eq(identity(row.complete_main),row.main)&&eq(identity(row.complete_donor),row.donor),"complete two-parent conflict bodies "+name);
    need(eq(audit.complete_shared_differences[name],{main:row.main,donor:row.donor,main_signature:row.main_signature,donor_signature:row.donor_signature}),"full conflict record bound "+name);
  }
  const mainBackward=packet.seven_complete_entries.backward_command.main.complete_body;
  const mainAssign=packet.seven_complete_entries.gradient_assign.main.complete_body;
  const donorAssign=packet.seven_complete_entries.gradient_assign.donor.complete_body;
  const extra=supplement.complete_sources.flatMap(s=>Object.entries(s.functions).map(([name,row])=>({name,row,part:s.part})));
  const clear=extra.find(x=>x.name==="ranknretain_v1_grad_clear");
  need(clear&&clear.part.parent==="donor3435"&&declared(clear.row.body)===clear.name,"complete original donor gradient clear body");
  need(eq(identity(clear.row.body),clear.row.identity)&&eq(clear.row.identity,shortPin(audit.donor_entry_closure[clear.name])),"exact donor gradient clear original identity");
  originalByName[clear.name]=clear.row.body;
  const mapping={...plan.complete_mapping,ranknf32dag_previous_backward_command:"main3692compat_previous_backward_command",ranknretain_v1_grad_clear:"main3692dag_ranknretain_v1_grad_clear"};
  const derivations=[];
  function renameComplete(original,originalName,targetName,callMapping,origin){
    need(declared(original)===originalName,"complete declaration before derivation "+originalName);
    P.originalFunctionChecks(originalName,original);
    let current=original;const stages=[];
    function edit(before,after){
      need(before!==after&&P.count(current,before)===1&&P.count(current,after)===0,"one complete unique derivation line "+targetName);
      const at=current.indexOf(before),next=current.replace(before,after);
      const row={before,after,occurrences:1,positions:[at],original:identity(current),derived:identity(next)};
      need(P.stage(current,row)===next,"complete line positive/global/coordinate inverse "+targetName);
      stages.push(row);current=next;
    }
    if(originalName!==targetName){
      const header=original.slice(0,original.indexOf("\n")+1);
      edit(header,header.replace("fn "+originalName+"(","fn "+targetName+"("));
    }
    for(const line of original.split("\n")){
      const match=/\{"function":"(\w+)"\}/.exec(line);
      if(!match)continue;
      const target=callMapping[match[1]]||match[1];
      if(target!==match[1])edit(line+"\n",line.replace('{"function":"'+match[1]+'"}','{"function":"'+target+'"}')+"\n");
    }
    P.originalFunctionChecks(targetName,current);
    let inverse=current;
    for(const row of stages.slice().reverse()){
      need(eq(identity(inverse),row.derived)&&P.count(inverse,row.after)===1,"exact reverse derivation stage "+targetName);
      const global=inverse.replace(row.after,row.before),at=row.positions[0];
      const coordinate=inverse.slice(0,at)+row.before+inverse.slice(at+row.after.length);
      need(global===coordinate&&eq(identity(global),row.original),"both complete source inverses "+targetName);
      inverse=global;
    }
    need(inverse===original,"complete original function restored "+targetName);
    const beforeCalls=calls(original),afterCalls=calls(current);
    need(beforeCalls.length===afterCalls.length,"all original call sites retained "+targetName);
    const completeCallMap=beforeCalls.map((r,i)=>{
      const n=afterCalls[i],target=callMapping[r.callee]||r.callee;
      need(n.callee===target&&r.arity===n.arity,"call ordinal, target and arity "+targetName+":"+i);
      return {ordinal:i,original:r.callee,target,arity:r.arity,original_complete:r.complete,derived_complete:n.complete};
    });
    const row={source_parent:origin,original_name:originalName,target:targetName,original:identity(original),derived:identity(current),
      complete_original:original,complete_derived:current,complete_source_stages:stages,complete_call_mapping:completeCallMap,
      non_name_HIA_tokens_unchanged:true,whole_function_global_and_coordinate_inverses:true};
    derivations.push(row);return current;
  }
  const additions=[];
  for(const row of plan.complete_additions){
    const origin=row.donor?"donor":"main";
    const original=row.donor?originalByName[row.donor]:mainBackward;
    const beforeName=row.donor||"backward_command";
    const derived=renameComplete(original,beforeName,row.name,row.donor?mapping:{},origin);
    need(derived===row.body&&eq(identity(derived),row.identity),"unchanged exact ordinary-plan addition "+row.name);
    additions.push({name:row.name,body:derived,identity:identity(derived)});
    targetByName[row.name]=derived;
  }
  const newClear=renameComplete(clear.row.body,clear.name,mapping[clear.name],mapping,"donor");
  additions.push({name:mapping[clear.name],body:newClear,identity:identity(newClear)});
  targetByName[mapping[clear.name]]=newClear;
  const newBackward=renameComplete(plan.entry.complete_donor,"backward_command","backward_command",mapping,"donor");
  need(newBackward===plan.entry.body&&mainBackward===plan.entry.original_main,"complete ordinary backward unchanged from fixed plan");
  const start="block start(s:mutbuf,node:u64,gradient:u64)\n";
  need(P.count(mainAssign,start)===1&&P.count(donorAssign,start)===1,"exact original gradient assignment tail boundary");
  const mainTail=mainAssign.slice(mainAssign.indexOf(start)),donorTail=donorAssign.slice(donorAssign.indexOf(start));
  need(mainTail===donorTail&&mainAssign.slice(0,mainAssign.indexOf(start))==="fn gradient_assign(s:mutbuf,node:u64,gradient:u64) -> (u64) effects(read,write,trap) entry(start)\n","whole current-main assignment tail retained in donor prelude");
  const newAssign=renameComplete(donorAssign,"gradient_assign","gradient_assign",mapping,"donor");
  need(newAssign.slice(newAssign.indexOf(start))===mainTail,"complete main gradient assignment tail untouched after mapping");
  const prefix=newAssign.slice(0,newAssign.indexOf(start));
  need(prefix.includes('{"function":"ranknmmad3128_selected"}')&&prefix.includes('{"function":"main3692dag_ranknretain_v1_target"}')&&prefix.includes('{"function":"main3692dag_ranknretain_v1_grad_clear"}'),"only explicit current-main selection and scoped clear prelude");
  const replacements=[
    {name:"backward_command",before:mainBackward,after:newBackward,original:identity(mainBackward),derived:identity(newBackward)},
    {name:"gradient_assign",before:mainAssign,after:newAssign,original:identity(mainAssign),derived:identity(newAssign)}
  ];
  const modified={...Object.fromEntries(additions.map(x=>[x.name,x.body])),...Object.fromEntries(replacements.map(x=>[x.name,x.after]))};
  need(additions.length===30&&Object.keys(modified).length===32,"exact two replacements and thirty added functions");
  const proposed=P.strictSource("hia-asm.v1 hepta.hia.program.v8 main3692_compatibility_fragment\n"+Object.values(modified).join(""));
  const signatureMap={...Object.fromEntries(Object.entries(audit.main_entry_closure).map(([n,r])=>[n,r.signature]))};
  for(const row of plan.complete_function_rows)signatureMap[row.target]=row.ABI;
  for(const [n,s] of Object.entries(proposed.signatures))signatureMap[n]=s;
  const callABIs=[];
  for(const [name,body] of Object.entries(modified)){
    const structure=P.originalFunctionChecks(name,body);
    need(structure.highest_slot<=2047&&structure.blocks<=256,"unchanged original function budgets "+name);
    for(const [ordinal,site] of calls(body).entries()){
      const sig=signatureMap[site.callee];
      need(sig&&sig[0].length===site.arity,"fully named current-main/new call ABI "+name+":"+ordinal+" "+site.callee);
      callABIs.push({caller:name,ordinal,callee:site.callee,arguments:site.arity,ABI:sig});
    }
  }
  for(const row of derivations){
    const from=one(row.complete_original).signatures[row.original_name],to=one(row.complete_derived).signatures[row.target];
    need(eq(from,to),"original complete function ABI retained "+row.target);
    for(const site of row.complete_call_mapping){
      const sourceRecord=audit.donor_entry_closure[site.original]||audit.main_entry_closure[site.original];
      const toSig=signatureMap[site.target];
      need(sourceRecord&&toSig&&eq(sourceRecord.signature,toSig),"unchanged complete callee ABI through mapping "+row.target+" -> "+site.target);
    }
  }
  need(guard.complete_result.checks===280&&guard.complete_result.guard_is_read_only===false,"frozen guard result has exact scope and actual census");
  let newGuard=0,oldGuard=0;
  for(const [name,body] of Object.entries(guard.complete_input.complete_guard_bodies)){
    if(Object.hasOwn(modified,name)){
      need(modified[name]===body,"frozen prefixed guard body matches complete donor derivation "+name);newGuard++;
    }else{
      const mainRecord=audit.main_entry_closure[name]||audit.complete_shared_differences[name]?.main;
      const supplemental=extra.find(x=>x.name===name&&x.part.parent==="main3692");
      need((mainRecord&&eq(identity(body),shortPin(mainRecord)))||(supplemental&&supplemental.row.body===body),"exact unchanged shared main guard body "+name);oldGuard++;
    }
  }
  need(newGuard===6&&oldGuard===45,"six fully derived prefixed guards and forty-five main guard functions");
  const previousAliases=[
    ["ranknmmad3128_input","ranknf32triple_previous_input"],
    ["ranknmmad3128_backward","ranknf32triple_previous_backward"],
    ["ranknf64suffix_preflight","ranknf32triple_previous_preflight"],
    ["ranknf64prefix_contains","ranknf32triple_previous_contains"],
    ["gradient_direct","classnll3410_previous_gradient_direct"]
  ].map(([name,alias])=>{
    const original=packet.seven_complete_entries[name].donor.complete_body;
    const body=original.replace("fn "+name+"(","fn "+alias+"(");
    const record=audit.main_entry_closure[alias];
    need(record&&eq(identity(body),shortPin(record)),"exact donor body preserved under main alias "+alias);
    return {original_name:name,current_main_alias:alias,original:identity(original),alias:identity(body),complete_original:original,complete_alias:body,edit_scope:"declaration only",main_record:record,downstream_semantic_equivalence_claimed:false};
  });
  const rootDispositions=Object.fromEntries(ROOTS.map(n=>[n,replacements.some(x=>x.name===n)?"replace_explicit":"preserve_main"]));
  const categories=[
    {key:"explicit_entry_composition",names:["backward_command","gradient_assign"],reason:"Explicit complete source replacement with donor declaration/callee ledgers, current-main fallback/tail, and original ABI."},
    {key:"main_owned_aware_wrapper",names:["private_tensor","rankn_descriptor_valid","ranknmmad3128_leaf","ranknmmad3128_any"],reason:"Preserve complete owned-aware main wrapper and its original old/new admission branches; the compatibility workers call these current names."},
    {key:"main_triple_successor",names:["ranknmmad3128_input","ranknmmad3128_backward","ranknf64suffix_preflight","ranknf64prefix_contains"],reason:"Preserve current F32 triple dispatch. Exact donor old entry remains under the recorded main previous alias; this is not a recursive semantic-equivalence claim."},
    {key:"main_loss_and_gradient_successor",names:["command","softmax_group","back_softmax_group","cross_entropy_probs","partial_check_node","gradient_direct","record_body","incoming_describe","softmax_forward_group","partial_apply_node","native_softmax_backward_add_f32"],reason:"Preserve current MSE/classification/softmax bodies, including MSE count-and-rank guard, graph parent metadata, and floating arithmetic changes."},
    {key:"main_optimizer_successor",names:["owned_optimizer_command","optimizer_audit_record","owned_adam_new_moment","owned_adam_element","owned_adam_blob","owned_adam_entry_at","owned_adam_word","owned_adam_fill_group","owned_adam_create","owned_adam_add_group","owned_adam_drop","owned_adam_zero","owned_adam_plan_group","owned_adam_versions_ready","owned_adam_apply","owned_adam_state_inventory","owned_adam_command","owned_adam_audit_state","owned_adam_audit_entry","owned_adam_audit_config","owned_adam_audit_record"],reason:"Preserve the exact current optimizer, AMSGrad, moment-layout, owned gradient and audit implementations; no donor optimizer body is substituted."},
    {key:"main_scalar_and_metadata_successor",names:["state_header","view_previous_typed_command","scalar_previous_typed_command","u1524_rankn_i64_cumsum_tensor","ranknmm_restore_v1_previous_argument"],reason:"Preserve current scalar/default dtype, typed metadata/cumsum and the already corrected 2474-byte Int64 argument admission. No older donor gateway is grafted."},
    {key:"current_main_unary_and_private_math",names:["ranknf64suffix_local","ranknf64suffix_forward","ranknf64suffix_step","ranknf64prefix_leaf","ranknf64prefix_previous_ranknf64suffix_chain","ranknf64prefix_previous_ranknf64suffix_graph","ranknf64double_inner_node","ranknf64double_inner","ranknf64partial_copy_seed","ranknf64partialversion_allocate_admit","ranknf64partialversion_unary_step","ranknf64partialversion_words"],reason:"Preserve main F32/F64 unary, prefix and private math dispatch. Body differences and current call targets remain explicit; ABI equality alone is not semantic compatibility."},
    {key:"donor_retention_or_DAG_change_not_globally_imported",names:["command_argument","partial_command","gradient_get_public","softmin_output_previous_retained_enable","retained_query","retained_enable","softmin_protocol_previous_command","ua2019_dtype_original_gradient_audit","ranknmmad3128_selected","ranknmmad3128_node","ranknmmad3128_gradient_public","ranknmmad3128_audit_shape","ranknshared3230_binding_count","ranknf64suffix_matmul_held_body","ranknf64suffix_previous_ranknmmad3128_node","ranknf64prefix_matmul_backward_body","ranknf64prefix_previous_ranknmmad3128_backward","ranknf64double_inner_direct","ranknf64double_inner_held","ranknf64double_outer_backward_body","ranknf64partial_retained_gate","ranknf64partial_apply"],reason:"Keep complete main bodies. Scoped ordinary57 workers do not replace public32 dispatch, shared global selectors, retained getters/setters/audits or main's strict active-retain gate. No full donor retention behavior is claimed."},
    {key:"other_donor_feature_kept_separate",names:["rng_command","rankn_command","rankn_i64_unary_tensor","ranknmmad3128_query_lookup","ranknf64prefix_previous_u1524_rankn_fill_admit","ranknf64prefix_previous_u1524_rankn_fill_lookup"],reason:"Keep current main. Owner69 bridge, Bool wrapper, donor public147/202 and fill widening are separate features, not silently merged by this seven-entry adapter."}
  ];
  const classified=categories.flatMap(c=>c.names);
  need(classified.length===87&&new Set(classified).size===87&&eq(classified.slice().sort(),Object.keys(audit.complete_shared_differences).sort()),"all eighty-seven changed shared functions have exactly one disposition");
  const changedShared=new Set(plan.changed_shared_in_donor_closure);
  const conflictRows=Object.entries(audit.complete_shared_differences).map(([name,record])=>{
    const c=categories.find(x=>x.names.includes(name)),replacement=replacements.find(x=>x.name===name);
    return {name,...record,category:c.key,disposition:replacement?"replace_explicit":"preserve_main",complete_body_evidence:"parent_audit.complete_changed_shared_bodies."+name,
      candidate:replacement?replacement.derived:record.main,in_original_worker_closure:changedShared.has(name),reason:c.reason,
      exact_main_alias:previousAliases.find(x=>x.original_name===name)?.current_main_alias||null,
      recursive_semantic_equivalence_claimed:false};
  });
  const dependencyClasses=[
    {names:["ranknmmad3128_leaf","private_tensor","rankn_descriptor_valid","ranknmmad3128_any"],class:"preserve_owned_aware_main",scope:"Current owned-aware wrappers remain live. Source guard proof binds the complete owned leaf path; no blanket old-donor equivalence."},
    {names:["ranknf64suffix_local","ranknf64prefix_leaf","ranknf64prefix_previous_ranknf64suffix_chain","ranknf64prefix_previous_ranknf64suffix_graph"],class:"preserve_current_unary_prefix_dtype_expansion",scope:"The exact main F32/F64 unary-prefix admission remains. Strict DAG terminal still uses leaf/plain predecessor, not broad unary input."},
    {names:["ranknf64double_inner_node","ranknf64double_inner"],class:"preserve_complete_current_dtype_predicates",scope:"The {F32,F64} membership is represented differently in complete bodies; retain main and its complete callees without calling all behavior equivalent."},
    {names:["ranknf64double_inner_direct","ranknf64double_inner_held","ranknf64suffix_previous_ranknmmad3128_node","ranknf64suffix_matmul_held_body"],class:"preserve_current_strict_retention_fields",scope:"Main retains original zero-field validation at 360/384/392; donor retained-binding relaxation is not globally transplanted."},
    {names:["ranknmmad3128_selected","ranknmmad3128_node"],class:"preserve_global_selector_use_scoped_DAG",scope:"Keep main global definitions; the new ordinary57 entry invokes only private prefixed DAG guards/workers."},
    {names:["ranknmmad3128_input"],class:"preserve_main_triple_successor",scope:"Main triple entry remains, including exact donor old alias. Scoped graph terminal independently stays leaf/plain."},
    {names:["ranknf64partial_retained_gate"],class:"preserve_active_retention_refusal",scope:"Main active nonleaf retain bit is refused with original error7. This candidate is not the full donor nonleaf-retain integration."}
  ];
  need(eq(dependencyClasses.flatMap(x=>x.names).sort(),[...changedShared].sort()),"eighteen shared changes exhaustively assigned to seven semantic classes");
  const protectedNames=["private_tensor","rankn_descriptor_valid","ranknmmad3128_leaf","ranknmmad3128_any","gradient_direct","ranknf64partial_retained_gate","ranknmm_restore_v1_previous_argument"];
  const protections=Object.fromEntries(protectedNames.map(name=>{
    const row=packet.complete_changed_shared_bodies[name];
    need(row&&!Object.hasOwn(modified,name),"protected complete current-main body is not replaced "+name);
    return [name,{identity:row.main,complete_body:row.complete_main}];
  }));
  need(protections.gradient_direct.complete_body.includes("mh42:bool = bool.and(mh32,mh41)")&&protections.gradient_direct.complete_body.includes("branch mh42 overlap"),"MSE count and rank conjunction unchanged");
  need(eq(protections.ranknmm_restore_v1_previous_argument.identity,{bytes:2474,sha256:"6a851dd2e822c035fe22a7cdca43ffa04c8d7eceeccc31b3c38142beee05fe17"}),"current main already contains final Int64 admission body");
  const draft={
    schema:"heptatorch.main3692.seven-entry-source-draft.v1",status:"SOURCE_DRAFT_PENDING_WHOLE_COMPOSITION_AND_RUNTIME",
    parents:{main:MAIN,donor:DONOR},root_dispositions:rootDispositions,
    replacements,additions,complete_shared_differences:audit.complete_shared_differences,
    complete_conflict_dispositions:conflictRows,complete_worker_dependency_classes:dependencyClasses,
    complete_mapping:mapping,complete_derivations:derivations,complete_alias_relationships:previousAliases,
    complete_call_ABI_checks:callABIs,complete_protected_current_main_bodies:protections,
    retained_assignment_tail:{main:identity(mainTail),donor:identity(donorTail),exact_bytes_equal:true,complete_tail:mainTail,
      prelude_scope:"gradient==0 only; original current-main selected plus scoped target/clear; otherwise exact main tail. Caller side-effects and live-owner acceptance remain subject to complete runtime regression."},
    guard:{packet:INPUTS.guard_packet,six_prefixed_sources_rederived:true,shared_main_sources_bound:45,read_only:false,
      normal_return_cleanup:true,trap_cleanup_claimed:false,whole_Owner_VM_equality_claimed:false},
    planned_population:{original_main_functions:3692,replaced_originals:2,unchanged_originals:3690,appended:30,candidate_functions:3722,actual_whole_candidate_identity:null},
    whole_source_composed:false,complete_original_transitive_callers:null,
    qualification:"HOLD",Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,
    full_donor_public32_retained_Bool_query_features_merged:false,latest_3439_retained57_and_Owner_merged:false,
    source_only_review_complete:false
  };
  const report={schema:"heptatorch.main3692.seven-entry-source-draft-review.v1",status:"PASS_COMPLETE_SMALL_SOURCE_DERIVATION_ONLY",checks:checks.length,complete_checks:checks,
    parents:draft.parents,input_pins:INPUTS,complete_output_pins:{draft:identity(JSON.stringify(draft,null,2)+"\n"),fragment:identity("hia-asm.v1 hepta.hia.program.v8 main3692_compatibility_fragment\n"+Object.values(modified).join(""))},
    complete_function_census:{replaced:replacements.map(x=>x.name),added:additions.map(x=>x.name),derivations:derivations.length,line_edits:derivations.reduce((n,r)=>n+r.complete_source_stages.length,0),call_ABIs:callABIs.length,conflicts:conflictRows.length,worker_changed_dependencies:changedShared.size,new_guards:6,main_guards:45},
    full_candidate:false,execution:{hosted_JS_source_derivation:true,Python:false,HIA_VM:false,native:false,Torch:false},qualification:"HOLD"};
  return {draft,report,fragment:"hia-asm.v1 hepta.hia.program.v8 main3692_compatibility_fragment\n"+Object.values(modified).join("")};
}