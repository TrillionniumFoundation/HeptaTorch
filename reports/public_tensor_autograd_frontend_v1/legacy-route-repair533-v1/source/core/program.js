function deriveAutograd533LegacyCore(input,U) {
  const checks=[];
  function need(ok,name){checks.push({name,passed:!!ok});if(!ok)throw Error("autograd legacy route: "+name);}
  function ident(s){return U.identity(s);}
  function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function json(o){return JSON.stringify(o,null,2)+"\n";}
  function edit(before,after,label){let at=0;while(at<before.length&&at<after.length&&before[at]===after[at])at++;let end=0;while(end<before.length-at&&end<after.length-at&&before[before.length-end-1]===after[after.length-end-1])end++;const e={label,offset:at,before:before.slice(at,before.length-end),after:after.slice(at,after.length-end)};need(before.slice(0,at)+e.after+before.slice(at+e.before.length)===after,label+" forward");need(after.slice(0,at)+e.before+after.slice(at+e.after.length)===before,label+" inverse");return e;}
  function replace(raw,before,after,label,ledger){need(raw.split(before).length===2,label+" unique");const at=raw.indexOf(before);ledger.push({label,offset:at,before,after});return raw.slice(0,at)+after+raw.slice(at+before.length);}
  const ns="tools/public_tensor_autograd_frontend_v1/",ts="tests/public_tensor_autograd_frontend_v1/",rs="tests/public_tensor_autograd_reference_v1/";
  need(input.schema==="heptatorch.public.autograd533.legacy-route-core-input.v1","exact input schema");
  need(input.parent_commit==="533c3ab9903ba4b53e119f7e506fa488bb9cf63b","exact failed production");
  const abi=JSON.parse(input.complete_parent_ABI), oldABI=JSON.parse(input.complete_parent_ABI);
  const profile=JSON.parse(input.complete_parent_profile), fixture=JSON.parse(input.complete_parent_fixture), oldFixture=JSON.parse(input.complete_parent_fixture);
  need(abi.complete_selected_functions.length===181,"all 181 original selected bodies");
  const byName=new Map(abi.complete_selected_functions.map(x=>[x.name,x]));
  for(const original of input.complete_new_route_bodies) {
    const row=JSON.parse(JSON.stringify(original));
    need(!byName.has(row.name),"new body name "+row.name);
    need(equal(ident(row.body),{bytes:row.bytes,sha256:row.sha256}),"whole body "+row.name);
    const header=/^fn ([^\s(]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(/.exec(row.body);
    need(header&&header[1]===row.name&&row.body.endsWith("end\n"),"complete body envelope "+row.name);
    const expectedABI=[header[2]?header[2].split(",").map(x=>x.split(":")[1]):[],header[3]?header[3].split(","):[],header[4].split(",").sort()];
    need(equal(expectedABI,row.ABI),"exact ABI "+row.name);
    const calls=[...row.body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]),seq=[...new Set(calls)];
    need(equal(seq,row.callees)&&equal(seq.map(n=>[n,calls.filter(x=>x===n).length]),row.complete_callee_multiplicities),"all ordered calls "+row.name);
    const op=row.origin.path, prefix="tools/current_runtime/main3777_streamed_linker_source_v1/";
    const path=op.startsWith(prefix)?op:prefix+op;
    need(row.module===path||prefix+row.module===path,"exact explicit module normalization "+row.name);
    const origin={path,commit:input.parent_commit,blob_sha:row.origin.blob_sha||row.origin.blob,bytes:row.origin.bytes,sha256:row.origin.sha256};
    need(/^[a-f0-9]{40}$/.test(origin.blob_sha)&&/^[a-f0-9]{64}$/.test(origin.sha256),"whole original module locator "+row.name);
    const existing=abi.complete_module_origins.find(x=>x.path===path);
    if(existing)need(equal({bytes:existing.bytes,sha256:existing.sha256},{bytes:origin.bytes,sha256:origin.sha256})&&existing.blob_sha===origin.blob_sha,"same module identity "+row.name);
    else abi.complete_module_origins.push(origin);
    delete row.origin;row.module=path;
    abi.complete_selected_functions.push(row);byName.set(row.name,row);
  }
  need(abi.complete_selected_functions.length===204,"181 preserved plus 23 exact route bodies");
  for(let i=0;i<181;i++)need(equal(abi.complete_selected_functions[i],oldABI.complete_selected_functions[i]),"old selected body unchanged "+i);
  const body=n=>{need(byName.has(n),"complete route body present "+n);return byName.get(n).body;};
  const edges=[
    ["tnew","descriptor"],["descriptor","typed_descriptor"],["typed_descriptor","unifiedhalf2876_previous_typed_descriptor"],
    ["unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor"],["f64ad_previous_typed_descriptor","scalar_previous_typed_descriptor"],["scalar_previous_typed_descriptor","alloc"],
    ["ranknf32dag_needs_pair","main3692dag_ranknf32dag_graph"],["main3692dag_ranknf32dag_graph","main3692dag_ranknf32dag_node_local"],["main3692dag_ranknf32dag_node_local","ranknmmad3128_basic"],
    ["main3722retain_selected","ranknmmad3128_selected"],["main3722retain_selected","main3692dag_ranknf32dag_graph"],
    ["gradient_get_public","ranknmmad3128_previous_gradient_get_public"],["ranknmmad3128_previous_gradient_get_public","publish_tensor"],["publish_tensor","retained_publish_original"],
    ["backward_command","main3692compat_previous_backward_command"],["main3692compat_previous_backward_command","ranknf64suffix_previous_backward_command"],
    ["ranknf64suffix_previous_backward_command","ranknmmad3128_previous_backward_command"],["ranknmmad3128_previous_backward_command","view_previous_backward_command"],
    ["view_previous_backward_command","backward_execute"],["backward_execute","halfmmad2962_previous_backward_execute"],
    ["halfmmad2962_previous_backward_execute","unifiedhalf2876_previous_backward_execute"],["unifiedhalf2876_previous_backward_execute","f64ad_previous_backward_execute"],
    ["f64ad_previous_backward_execute","dtype_original_backward_execute"],["dtype_original_backward_execute","mark_graph"],
    ["mark_graph","history_preflight_saved"],["history_preflight_saved","history_original_partial_check_node"],
    ["retained_reserve","retained_reserve_one"],["retained_reserve_one","descriptor"],["retained_apply","retained_sum_layout"],["retained_apply","gradient_assign"],
    ["f64ad_previous_gradient_assign","gradient_reference_retain"],["f64ad_previous_gradient_assign","gradient_unbind"],["gradient_unbind","gradient_reference_release"],
    ["gradient_reference_release","ua2019_gradient_reference_release"],["ua2019_gradient_reference_release","node_release"],
    ["release_backward_scratch","history_original_release_backward_scratch"]
  ];
  for(const [caller,callee] of edges)need(byName.get(caller)?.callees.includes(callee),"complete current direct edge "+caller+" -> "+callee);
  const snippets=[
    ["scalar_previous_typed_descriptor",'v714:u64 = call(v682,v713) {"function":"alloc"}'],
    ["scalar_previous_typed_descriptor",'v753:u64 = call(v734,v752,v749) {"function":"putw"}'],
    ["scalar_previous_typed_descriptor",'v758:u64 = call(v734,v755,v757) {"function":"putw"}'],
    ["alloc",'v78:u64 = call(v44,v77,v48) {"function":"putw"}'],
    ["alloc",'v79:u64 = const() {"value":9223372036854775808}'],
    ["ranknmmad3128_basic",'v14:u64 = const() {"value":160}'],
    ["ranknmmad3128_basic",'v34:u64 = const() {"value":256}'],
    ["owned_rankn_adam_basic",'v14:u64 = const() {"value":160}'],
    ["owned_rankn_adam_basic",'v34:u64 = const() {"value":256}'],
    ["ranknmmad3128_selected",'v43:bool = compare.gt(v39,v42)'],
    ["ranknmmad3128_selected",'v45:bool = compare.gt(v41,v44)'],
    ["retained_publish_original",'public_word:u64 = select(already_public,previous_public_word,v163)'],
    ["history_original_partial_check_node",'v26:u64 = const() {"value":10}'],
    ["history_original_partial_check_node",'branch v19 b3(v11) b4(v11,v12,v13)'],
    ["retained_apply",'v220:u64 = call(v219,v209) {"function":"scalar_add_preserving_bits"}'],
    ["retained_apply",'v231:u64 = call(v221,v230,v229) {"function":"put4"}'],
    ["gradient_unbind",'v32:u64 = call(v18,v30,v31) {"function":"putw"}']
  ];
  for(const [n,s] of snippets)need(body(n).includes(s),"fixed source selection/layout/release statement "+n+" "+s);
  need(!body("retained_publish_original").includes('"function":"native_softmin_protocol_public_acquire"'),"canonical getter does not call acquire");
  need(!body("gradient_unbind").includes('"value":200'),"clear does not mutate held public-reference word");
  for(const n of ["history_original_release_backward_scratch","history_release_reservations"])need(!body(n).includes('"value":160')&&!body(n).includes('"value":256'),"scratch cleanup does not erase legacy route markers "+n);
  const route={
    schema:"heptatorch.public.main3777.canonical-lowrank-matmul-route.v1",
    source:abi.source,Owner:abi.Owner,complete_body_names:input.route_names,
    complete_direct_edges:edges,original_failed_run:input.original_failure,
    domain:{dtype:"F32",ranks:[0,1,2,3,4],operands:"Runtime.tensor leaves or successful tracked public32 outputs",other_operation_results_and_gradient_wrappers_not_operands:true},
    selection:{
      leaf_kind:0,matmul_kind:25,successful_requires_grad_descriptor_keeps_nonzero_fields:[160,256],
      zero_element_allocation_also_returns_tagged_pointer_and_nonzero_hold:true,
      rankn_basic_requires_legacy_fields_zero:true,selected_rankn_matmul_requires_parent_rank_above_four:true,
      graph_pair_requires_existing_selected_graph:true,source_induction_excludes_selected_graph_in_this_domain:true,
      saved_release_does_not_zero_legacy_workspace_or_hold:true
    },
    backward:{wrong_seed_status:2,freed_status:10,freed_check:"history_original_partial_check_node",released_field_offset:328,
      no_public57_or_Owner_status_remapping:true,RuntimeError_reference_unchanged:true},
    publication:{getter:"ranknmmad3128_previous_gradient_get_public",publish:"retained_publish_original",
      repeated_existing_handle_acquires_reference:false,extra_public41_per_repeated_getter:0,
      tracked_matmul_output_remains_eligible_operand:true,selected_balance_helper_retained_but_not_admitted:true},
    retained:{reserve_each_backward_fresh_private_descriptor:true,accumulation_reads_old_and_writes_new_descriptor:true,
      binding_replacement_retains_new_then_unbinds_old:true,clear_releases_only_binding_reference:true,
      live_public_gradient_blocks_graph_collection:true,republish_after_public_release_uses_native_slot_generation:true},
    source_only:true,actual_case30_through32_received:false,actual_HIA_or_native_reexecuted:false,
    complete_transitive_HIA_closure_reproved:false
  };
  abi.scope.selected_matmul_or_DAG_getter_not_admitted=true;
  abi.scope.selected_matmul_operand_provenance="Runtime.tensor leaves or previous tracked native32 results; rank0..4 legacy inline metadata excludes selected DAG";
  abi.canonical_matmul_route=route;
  profile.domain.grad_get="public91 canonical for this complete rank0..4 F32 domain, including tracked legacy kind25 matmul; repeated live publication sends no extra public41";
  profile.autograd_contract.public91_repeated_getter="same live wrapper; the admitted low-rank legacy getter preserves the original public reference and sends no balancing release";
  profile.autograd_contract.selected_matmul_DAG_not_admitted=true;
  profile.autograd_contract.canonical_matmul_route={ABI_field:"canonical_matmul_route",rank_domain:[0,1,2,3,4],extra_public41_per_repeated_getter:0,selected_helper_controls_remain_non_native:true};
  const profileRaw=json(profile),runtimeEdits=[];
  let runtime=input.complete_parent_runtime;
  runtime=replace(runtime,"_SPEC = "+JSON.stringify(ident(input.complete_parent_profile)),"_SPEC = "+JSON.stringify(ident(profileRaw)),"exact corrected source-owned profile",runtimeEdits);
  runtime=replace(runtime,"creation, add, sum, mul, relu, selected matmul and ordinary first-order autograd","creation, add, sum, mul, relu, legacy matmul and ordinary first-order autograd","accurate admitted matmul description",runtimeEdits);
  runtime=replace(runtime,
    "                # Native32 plus this closed operand provenance selects the\n                # fixed F32 kind25 graph exactly when requires_grad is one.\n                # Untracked results remain valid tensors, but are not silently\n                # classified as another admissible graph input.\n                result._grad_acquires = fact[\"requires_grad\"] == 1\n                result._matmul_operand = result._grad_acquires",
    "                # Successful F32 rank0..4 descriptors keep their original\n                # inline workspace and hold, including empty tensors. This\n                # closed provenance therefore uses the canonical legacy91\n                # publication; it does not acquire an extra public reference.\n                # Tracked results remain eligible for another native32.\n                result._grad_acquires = False\n                result._matmul_operand = fact[\"requires_grad\"] == 1",
    "canonical low-rank getter ownership separate from operand provenance",runtimeEdits);
  let back=runtime;for(const e of [...runtimeEdits].reverse()){need(back.slice(e.offset,e.offset+e.after.length)===e.after,e.label+" reverse coordinate");back=back.slice(0,e.offset)+e.before+back.slice(e.offset+e.after.length);}
  need(back===input.complete_parent_runtime,"all three complete Runtime edits invert");
  function method(raw,name){const at=raw.indexOf("    def "+name+"(");need(at>=0,"method "+name);let end=raw.indexOf("\n    def ",at+1);if(end<0)end=raw.length;return raw.slice(at,end);}
  for(const n of ["_grad","_balance_grad_acquire_locked","_clear_grad","_retain_grad","tensor","close"])need(method(runtime,n)===method(input.complete_parent_runtime,n),"unchanged complete production method "+n);
  need(fixture.cases.length===32&&fixture.cases[28].name===input.original_failure.case,"exact four-case extension");
  need(fixture.cases[28].actions[34].native_status===7&&fixture.cases[28].actions[34].torch_exception==="RuntimeError","exact erroneous freed assertion");
  fixture.cases[28].actions[34].native_status=10;
  for(let i=0;i<fixture.cases.length;i++){
    const expected=JSON.parse(JSON.stringify(oldFixture.cases[i]));
    if(i===28)expected.actions[34].native_status=10;
    need(equal(fixture.cases[i],expected),"entire numerical/action case preserved except one freed code "+i);
  }
  const lineage=fixture.matmul_extension;
  lineage.prior_incorrect_current_error_derivation=JSON.parse(JSON.stringify(lineage.current_error_derivation));
  lineage.current_error_derivation={
    historical_freed_status:10,current_freed_status:10,
    complete_current_check:body("history_original_partial_check_node"),
    complete_current_backward_dispatch:body("backward_command"),
    complete_current_graph_selector:body("main3692dag_ranknf32dag_graph"),
    complete_current_layout_admission:body("ranknmmad3128_basic"),
    source_route:route,
    reason:"The admitted rank0..4 public1/public32 provenance retains nonzero inline workspace/hold fields. The new selected-DAG layout declines; the original legacy saved-state preflight returns exactly10 after release. The actual original frame1847 confirms10; the failed7 assertion is retained as history."
  };
  lineage.repeated_getter_obligation="one canonical native91; no additional public41 for an already-live gradient; the wrapper remains owned until explicit close or queued finalization";
  const bodies=abi.complete_selected_functions;
  for(const n of route.complete_body_names)need(bodies.some(x=>x.name===n),"route fully included in actual ABI source check "+n);
  const paths={
    [ns+"package/heptatorch/tensors.py"]:runtime,
    [ns+"package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json"]:profileRaw,
    [ns+"current-ABI.json"]:json(abi),
    [ts+"autograd-fixtures.json"]:json(fixture),
    [rs+"fixtures.json"]:json(fixture)
  };
  const before={
    [ns+"package/heptatorch/tensors.py"]:input.complete_parent_runtime,
    [ns+"package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json"]:input.complete_parent_profile,
    [ns+"current-ABI.json"]:input.complete_parent_ABI,
    [ts+"autograd-fixtures.json"]:input.complete_parent_fixture,
    [rs+"fixtures.json"]:input.complete_parent_fixture
  };
  const ledger={};for(const [p,raw] of Object.entries(paths))ledger[p]={before_identity:ident(before[p]),after_identity:ident(raw),complete_edits:p.endsWith("tensors.py")?runtimeEdits:[edit(before[p],raw,p)]};
  need(equal(fixture.host_rejections,oldFixture.host_rejections)&&equal(fixture.lifetime,oldFixture.lifetime)&&equal(fixture.native_final_audit,oldFixture.native_final_audit),"all host/lifetime/native-audit requirements unchanged");
  need(fixture.cases.reduce((n,x)=>n+x.actions.length,0)===408,"408 exact original actions");
  return {schema:"heptatorch.public.autograd533.legacy-route-core-result.v1",status:"PASS_SOURCE_LEGACY_ROUTE_CORRECTION_ONLY",
    complete_files:paths,complete_derivations:ledger,complete_source_route:route,complete_checks:checks,checks:checks.length,
    original_failure_retained:input.original_failure,whole_original_HIA_Owner_Session_unchanged:true,
    actual_Python_executed:false,HIA_or_native_reexecuted:false,Torch_executed:false,
    actual_case30_through32_received:false,full_frontend_qualified:false};
}
