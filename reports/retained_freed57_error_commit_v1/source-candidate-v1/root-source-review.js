function reviewRetainedFreed57Root(packet,parent,priorParsed,identity) {
 const checks=[]; const need=(ok,label)=>{if(!ok)throw Error("root retained57 source admission: "+label);checks.push(label);};
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const C=packet.complete_contract,D=packet.complete_candidate;
 const pin=(s,p,label)=>need(equal(identity(s),{bytes:p.bytes,sha256:p.sha256}),label);
 pin(parent,C.parent_source,"complete root3434 parent bytes");
 pin(D.complete_candidate_helpers,C.helpers,"complete four helper bytes");
 pin(D.complete_candidate_Owner,C.candidate_Owner,"complete candidate Owner bytes");
 pin(packet.complete_original_Owner,C.parent_Owner,"complete original Owner bytes");
 const composed=new Function("return ("+packet.complete_composer+");")()(parent,packet.complete_original_Owner,D.complete_candidate_helpers,D.complete_candidate_Owner,C,identity);
 pin(composed.source,C.candidate_source,"complete resulting3438 source");
 need(composed.source.slice(0,parent.length)===parent&&composed.source.slice(parent.length)===D.complete_candidate_helpers,"full source literal prefix and exact new suffix");
 const primitives=new Function("return ("+packet.complete_original_source_parser+");")()(identity);
 const parsed=primitives.strictSource(composed.source);
 need(parsed.functions===3438&&parsed.order.length===3438,"candidate complete function census3438");
 need(equal(parsed.order.slice(0,3434),priorParsed.order),"original3434 order remains exact");
 for(const n of priorParsed.order)need(parsed.definitions[n]===priorParsed.definitions[n],"whole original function preserved "+n);
 need(equal(parsed.order.slice(3434),C.helper_names),"only exact four helper definitions appended");
 for(const row of packet.complete_admission_closure){need(parsed.definitions[row.name]===row.body,"original admission closure whole body "+row.name);pin(row.body,row,"original admission body identity "+row.name);}
 for(const [n,row] of Object.entries(packet.complete_selected_current_functions))need(parsed.definitions[n]===row.body,"selected original current body crossbound "+n);
 const defBodies=s=>{const matches=[...s.matchAll(/^fn (\w+)\([^\n]* entry\(\w+\)\n/gm)];return Object.fromEntries(matches.map((m,i)=>[m[1],s.slice(m.index,i+1<matches.length?matches[i+1].index:s.length)]));};
 const oldOwner=defBodies(packet.complete_original_Owner),nextOwner=defBodies(D.complete_candidate_Owner);
 need(Object.keys(oldOwner).length===10&&equal(Object.keys(oldOwner),Object.keys(nextOwner)),"same ten actual Owner definitions and order");
 for(const n of Object.keys(oldOwner).filter(x=>x!=="step_impl"))need(oldOwner[n]===nextOwner[n],"unchanged complete Owner definition "+n);
 let forward=packet.complete_original_Owner;
 for(const e of C.complete_Owner_derivation.edits){pin(forward,e.whole_before,"whole Owner edit predecessor "+e.label);need(forward.slice(e.offset,e.offset+e.before.length)===e.before&&forward.split(e.before).length===2,"unique exact Owner edit "+e.label);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);pin(forward,e.whole_after,"whole Owner edit successor "+e.label);}
 need(forward===D.complete_candidate_Owner,"whole Owner forward result");
 let inverse=forward;
 for(const e of [...C.complete_Owner_derivation.edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse Owner replacement "+e.label);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
 need(inverse===packet.complete_original_Owner,"whole Owner reverse recovers original");
 const prepare=parsed.definitions.retainedfreed57_v1_prepare;
 need(prepare.includes('branch rf_audit_complete prepared() refuse(rf_audit_audit_s,rf_audit_status)\n'),"completion requires original full audit success");
 need(prepare.split("ret(rf_prepared_completed_legal_transition)").length===2,"one exact success-marker return");
 need(!/"function":"(?:ranknf32dag_run|ranknf32dag_apply|release_backward_saved_body|entry)"/.test(D.complete_candidate_helpers),"new transition does not execute backward or recreate Saved");
 const step=nextOwner.step_impl;
 need(step.indexOf("_ = loan.end(rf57_retained_prepare_loan)")<step.indexOf("branch rf57_retained_prepare_ready"),"trial borrow ends before selection dispatch");
 need(step.includes('rf57_retained_prepare_ready:bool = bool.and(rf57_retained_prepare_selected,rf57_retained_prepare_clean)'),"Owner commit requires completion and zero internal error");
 need(step.includes('rf57_retained_commit_freed_error:u64 = const() {"value":7}'),"committed result retains original public error7");
 const oldTail=oldOwner.step_impl.slice(oldOwner.step_impl.indexOf("block execute(")),nextTail=step.slice(step.indexOf("block execute("));
 need(oldTail===nextTail,"complete old entry dispatch semantic142 commit retry and abort tail unchanged");
 const names=Object.keys(parsed.definitions),missing=[];
 for(const n of names)for(const m of parsed.definitions[n].matchAll(/"function":"(\w+)"/g))if(!Object.hasOwn(parsed.definitions,m[1]))missing.push({from:n,to:m[1]});
 const originalMissing=[];
 for(const n of Object.keys(priorParsed.definitions))for(const m of priorParsed.definitions[n].matchAll(/"function":"(\w+)"/g))if(!Object.hasOwn(priorParsed.definitions,m[1]))originalMissing.push({from:n,to:m[1]});
 need(equal(missing,originalMissing),"complete parent external call occurrences unchanged; no new helper external call");
 need(equal([...new Set(missing.map(x=>x.to))].sort(),["cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"]),"same nine original native support symbols");
 need(equal(parsed.imports,priorParsed.imports),"all aggregate external imports unchanged");
 const roster=packet.complete_roster;
 need(roster.files.length===8&&roster.total_bytes===196125&&packet.files.length===8,"eight frozen source publication files");
 for(const f of packet.files){const r=roster.files.find(x=>x.path===f.path);need(Boolean(r)&&r.blob===f.blob&&r.bytes===f.bytes&&r.sha256===f.sha256,"roster identity "+f.path);pin(f.content,f,"entire proposed file "+f.path);}
 return {schema:"HEPTATORCH_RETAINED_FREED57_ROOT_SOURCE_ADMISSION_V1",status:"PASS_SOURCE_ONLY_ACTUAL_HIA_OWNER_AND_TORCH_PENDING",parent:identity(parent),source:identity(composed.source),Owner:identity(D.complete_candidate_Owner),checks,check_count:checks.length,author_replay:{entire_result_reproduced:true,typed_interface_checks:5691,commit_boundary_checks:171},scope:{independent_complete_parent_recovered_from_root_bool_source_inverse:true,complete_source_composer_executed_in_hosted_JS:true,original3434_bodies_unchanged:3434,original_Owner_definitions_unchanged:9,new_aggregate_functions:4,original_Owner_source_edits:3,source_HIA_execution:false,native_owner_execution:false,native_compile:false,Torch_execution:false,actual_original_six_binding_report_received:false,old_failures_preserved:true,combined_with_Bool3435:false},manual_review:["Selector admits one ordinary57 with explicit same-shape plain F32 seed and an already-freed retained rank5..64 root.","Existing capture is followed by original finalization, binding validation and public53 complete audit before the completion marker.","Owner response stays error7; the audited trial is committed through the existing semantic path.","Unselected paths use the unchanged original entry; failed selected trials use original disposal/growth retry.","Source review does not establish the missing actual original six-binding delta or native application compatibility."]};
}
