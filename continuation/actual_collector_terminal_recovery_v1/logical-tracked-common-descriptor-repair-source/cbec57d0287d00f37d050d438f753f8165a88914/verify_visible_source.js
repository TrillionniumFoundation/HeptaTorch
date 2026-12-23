function verifyCommon131VisibleSource(H,D,P,X,I,C,WF) {
 const checks=[],need=(name,ok)=>{if(!ok)throw Error("common131 "+name);checks.push(name);};
 const canon=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
 const same=(a,b)=>canon(a)===canon(b),id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const bodies=new Map(D.rows.map(r=>[r.role,r])),indexes=new Map(X.map(x=>[x.exact.role,x.exact]));
 need("exact26-whole4-INDEX0-missing",D.rows.length===26&&bodies.size===26&&D.indexes.length===4&&X.length===4&&D.missing.length===0);
 for(const r of D.rows)need("complete identity "+r.role,same(H.identity(r.raw),r.identity));
 for(const k of ["compilation","logical","common","gate"]){need("exit0 "+k,bodies.get(k+"-exit").raw==="0\n");need("empty-stderr "+k,bodies.get(k+"-stderr").raw==="");}
 const G=P["common-gate"].value,S=P.summary.value,CP=P.compilation.value,A=P["complete-ancestor-descriptor-controls"].value,L=P["logical-gate"].value,T=P["tracked-gate"].value;
 for(const [name,v]of [["gate",G],["summary",S]]){need("SOURCE-status "+name,v.status==="PASS_ACTUAL_LOGICAL_TRACKED_COMMON_PIPELINE_SOURCE_ONLY"&&v.actual_CPython===true&&v.source_only===true&&v.actual_HIA_compiler===false&&v.actual_native===false&&v.actual_Torch===false&&v.full_PyTorch_qualification===false&&v.native_entrypoints_remain_HELD===true);need("exact-current-input "+name,same(v.pipeline_input,I.pin));}
 need("all767-compiled-inputs",same(CP.complete_inputs,I.object.files)&&CP.complete_inputs.length===767);
 need("all300-complete-python-inputs",same(CP.compiled_python,I.object.files.filter(p=>p.path.endsWith(".py")))&&CP.compiled_python.length===300);
 need("actual-compile-status",CP.status==="PASS_ACTUAL_WHOLE_SOURCE_COMPILATION_ONLY"&&CP.actual_CPython===true&&same(CP.whole_input,I.pin));
 need("all3-embedded-program-bodies",same(CP.embedded,WF.map(p=>H.identity(p.source)))&&WF.length===3);
 const values={complete_inputs:767,compiled_Python:300,complete_imported_helpers:9,code_fixture_routes:9,complete_code_fixture_literal_edits:63,descriptor_control_count:12,descriptor_positive_cases:73,descriptor_refusal_cases:646,descriptor_allowlist_occurrences:358,descriptor_distinct_physical_paths:73,complete_four_parent_routes:256,complete_F64_to_tracked_routes:64,tracked_source_controls:277,tracked_preserve_controls:97,tracked_commit_controls:180,portable_rejections:14,plan_pin_controls:10,selector_controls:3,logical_method_controls:322,logical_composition_controls:18,logical_report_boundary_controls:7,native_entry_guard_controls:8,input_rejections:2,original_family_rejections:3,original_logical_binding_rejections:2,original_logical_plans:8,original_logical_calls_per_cold:840};
 for(const [k,v]of Object.entries(values))need("current-gate "+k,G[k]===v);
 need("original-classifier-counts",same(G.original_classifier_controls,[76,106,193])&&same(S.predecessor_classifier_controls,[76,106,193]));
 need("native-remains-held",G.current_Runtime_and_qualifier_remain_HELD===true&&G.native_qualification_granted===false&&S.new_Runtime_or_suite_admitted===false&&S.numerical_qualification_granted===false);
 need("summary-complete-gate-binding",same(S.complete_common_source_gate,bodies.get("common-gate").identity));
 need("summary-stdout-whole-value",same(S,P["gate-stdout"].value));
 for(const[k,role]of [["complete_report","common-report"],["complete_fresh_logical_source_report","logical-report"],["complete_fresh_owner_source_report","tracked-report"]]){
  const x=indexes.get(role);need("same complete INDEX identity "+role,same(G[k].identity,x.fact.identity)&&same(S[k],x.fact.identity));
  need("same complete INDEX path "+role,G[k].path===x.fact.path);
  for(const[n,v]of Object.entries(G[k].physical))need("exact physical field "+role+"/"+n,same(v,x.fact.physical[n]));
 }
 need("whole-logical-gate-bound",same(G.complete_fresh_logical_final_gate.identity,bodies.get("logical-gate").identity));
 need("whole-descriptor-report-bound",same(G.complete_ancestor_descriptor_controls.identity,bodies.get("complete-ancestor-descriptor-controls").identity));
 need("same-compiler-summary",same(P["compilation-stdout"].value.complete_report,bodies.get("compilation").identity)&&P["compilation-stdout"].value.python===300);
 need("actual-descriptor-controls-status",A.status==="PASS_ACTUAL_FIXED_DESCRIPTOR_BOUNDARY_SOURCE_ONLY"&&A.actual_CPython===true&&A.actual_file_IO===true&&A.actual_HIA_compiler===false&&A.actual_native===false&&A.actual_Torch===false&&A.numerical_qualification===false);
 const inv=A.complete_inventory;
 need("five complete original containers",inv.source_containers.length===5&&same(inv.source_containers.map(x=>({role:x.role,pin:x.pin})),C.source_containers)&&inv.source_containers.every(x=>x.whole_original_bytes_verified===true&&same(Object.keys(x).sort(),["pin","role","whole_original_bytes_verified"])));
 for(const k of ["selected_consumer_positions","decorated_descriptor_occurrences","canonical_descriptor_occurrences","unique_full_descriptors","distinct_physical_paths","duplicate_aliases","occurrences_by_container","bindings","unknown_metadata_accepted","source_descriptor_bytes_changed","original_four_field_reader_changed"])need("whole immutable descriptor census "+k,same(inv[k],C[k]));
 need("all73-real-descriptor-delegations",inv.actual_decorated_request_count===73&&inv.actual_distinct_decorated_paths===73&&inv.all_fixed_decorated_paths_read===true&&inv.actual_decorated_requests.length===73);
 const requestNames=new Set(inv.actual_decorated_requests.map(r=>r.path));need("all73-request-paths",C.bindings.every(b=>requestNames.has(b.canonical_pin.path))&&inv.actual_decorated_requests.every(r=>r.requests===1));
 const sizes=[73,73,87,73,73,73,73,73,73,42,4,2];need("12-original-descriptor-control-groups",A.control_count===12&&A.controls.length===12);
 for(let i=0;i<12;i++){const g=A.controls[i];need("descriptor group "+i,g.status==="PASS"&&g.details.length===sizes[i]);for(const [j,d]of g.details.entries()){if(i===1){need("positive descriptor "+j,same(d.pin,C.bindings[j].canonical_pin)&&same(d.whole_identity,id(d.pin))&&d.same_complete_bytes===true&&d.original_reader_calls===2);}else if(i===0){need("original strict refusal "+j,d.path===C.bindings[j].canonical_pin.path&&d.complete_error==="exact bound source input");}else if(i===10){need("unknown canonical refusal "+j,d.original_registry_delegations===1&&d.complete_error==="exact bound source input");}else {need("before-delegation refusal "+i+"/"+j,d.delegated_reader_calls===0&&typeof d.complete_error==="string"&&d.complete_error.length>0);}}}
 need("all-exact-descriptor-control-counters",A.positive_full_descriptor_cases===73&&A.original_four_field_refusals===73&&A.changed_descriptor_refusals_before_delegation===569&&A.canonical_unknown_identity_refusals===4&&A.total_refusal_cases===646&&A.exact_canonical_delegations===150);
 const guards=P["complete-native-entry-guards"].value;
 need("all8-native-entry-guards",guards.count===8&&guards.controls.length===8&&guards.actual_native===false);
 for(const g of guards.controls)need("held-entry "+g.name,g.status==="PASS"&&g.actual_native===false&&g.expected_error.startsWith("HELD:")&&g.complete_traceback.endsWith(g.expected_error+"\n"));
 const refuses=P["complete-common-source-refusals"].value;
 for(const[k,n]of [["input_controls",2],["original_family_controls",3],["original_logical_binding_controls",2]])need("original boundary "+k,refuses[k].length===n&&refuses[k].every(c=>c.status==="REJECTED"&&typeof c.complete_error==="string"&&c.complete_error.length>0));
 const routes=P["complete-code-fixture-routes"].value;
 need("9-complete-code-fixture-routes",routes.length===9&&same(routes.map(r=>r.complete_literal_edits),[5,10,8,20,1,1,9,6,3]));
 for(const r of routes)need("whole route receipts "+r.role,same(r.whole_forward,id(r.after))&&same(r.whole_inverse,id(r.before)));
 const F=P["complete-original-logical-finite-binding"].value;
 need("8-full-finite-plans",F.complete_plans.length===8&&F.complete_plans.reduce((s,p)=>s+p.calls_per_child,0)===840&&F.current_composition_admitted===false&&F.actual_native===false&&F.actual_Torch===false);
 for(const p of F.complete_plans)need("finite plan "+p.key,same(p.complete_plan_identity,id(p.complete_plan))&&same(p.complete_fixture_identity,id(p.complete_fixture))&&p.actual_native===false&&p.actual_Torch===false&&p.expected_case_names.length===p.calls_per_child);
 need("finite1680-and840-not-claimed",S.original_logical_finite_numeric_scope.two_native_reference_comparisons_if_later_executed===1680&&S.original_logical_finite_numeric_scope.native_cold_comparisons_if_later_executed===840&&S.original_logical_finite_numeric_scope.actual_native_calls===0&&S.original_logical_finite_numeric_scope.actual_Torch_calls===0&&S.original_logical_finite_numeric_scope.original_child_timeout_seconds===600);
 need("seven-original-family-scope",same(S.original_seven_family_numeric_scope,P["complete-seven-family-ancestry"].value.numeric_scope));
 need("logical-whole-small-gate-counts",L.method_controls===322&&L.logical_controls===172&&L.composition_controls===18&&L.report_json_boundary_controls===7&&L.method_report_tuple_field_count===684&&L.current_constructor_and_qualifier_are_HELD===true&&L.actual_native===false);
 need("tracked-whole-small-gate-counts",T.current_classifier_controls===277&&T.current_preserve_controls===97&&T.current_commit_controls===180&&T.actual_native===false);
 for(const role of ["logical-original-emitter-controls","emitter-controls"]){const E=P[role].value;need("two-bounded-emitter-controls "+role,E.passed_controls===2&&E.controls.length===2&&E.actual_CPython===true&&E.actual_native===false&&E.console_bytes_limit===2097152);}
 for(const [role,x]of indexes)need("unread-original-INDEX-boundary "+role,x.complete_file_read===true&&x.complete_local_file_retained===true&&x.partial_payload_emitted===false&&x.console_bytes_limit===2097152);
 return {schema:"heptatorch.actual-common131.visible-source-review.v1",status:"PASS_ACTUAL_COMMON_SOURCE26_WHOLE4_INDEX_NATIVE_HELD",check_count:checks.length,checks,whole_count:26,whole_bytes:D.rows.reduce((s,r)=>s+r.identity.bytes,0),INDEX_count:4,missing_count:0,descriptor_control_groups:12,descriptor_positive_cases:73,descriptor_refusal_cases:646,actual_SOURCE_CI_success:true,actual_native:false,actual_HIA_compiler:false,actual_Torch:false,whole_INDEX_bodies_read:false,current_native_activation_granted:false,complete_current_common_report_readback_pending:true,full_PyTorch_qualification:false};
}
