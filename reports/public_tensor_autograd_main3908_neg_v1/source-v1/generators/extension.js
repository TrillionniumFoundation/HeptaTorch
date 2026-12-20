function createNegationExtension(input,U) {
  function need(x,label){if(!x)throw Error(label);}
  const source=input.current_source,native=input.current_native,owner=input.current_Owner;
  const parent=JSON.parse(input.complete_parent_fixture),current=JSON.parse(input.complete_current_fixture);
  need(parent.cases.length===32&&current.cases.length===40,"complete old32 and current40 fixtures");
  const selected=input.complete_selected_route_bodies, extras=input.complete_additional_bodies;
  const all={};for(const row of [...selected,...extras]){need(!all[row.name],"unique neg source name");need(U.identity(row.body).bytes===row.bytes&&U.identity(row.body).sha256===row.sha256,"whole source body");all[row.name]=row;}
  const modules={};for(const row of input.complete_module_origins){need(!modules[row.path],"unique source module");modules[row.path]=row;}
  const ordered=input.complete_forward_route;
  need(ordered[0]==="softmin_protocol_previous_command"&&ordered.at(-1)==="native_f32_negative_preserve"&&ordered.length===22,"entire selected forward wrapper route");
  const edges=ordered.slice(1).map((n,i)=>[ordered[i],n]);
  edges.push(["native_f32_negative_preserve","record"],["native_f32_negative_preserve","to_view_refresh"],["native_f32_negative_preserve","integer_pointwise_layout"],["partial_apply_node_gradient","back_unary"],["back_unary","negf"],["back_unary","gadd"],["gadd","incoming_gadd"],["retained_apply","incoming_address"],["retained_apply","scalar_add_preserving_bits"]);
  for(const [a,b]of edges)need(all[a]&&all[b]&&all[a].callees.includes(b),"actual exact direct edge "+a+" -> "+b);
  let restore=input.complete_current_API;
  for(const e of [...input.complete_API_edits].reverse()){
    need(restore.slice(e.offset,e.offset+e.after.length)===e.after,"whole API inverse coordinate");
    restore=restore.slice(0,e.offset)+e.before+restore.slice(e.offset+e.after.length);
  }
  need(restore===input.complete_parent_API,"whole API inverse");
  const result={
    schema:"heptatorch.public.tensor-neg-main3908-source-extension.v1",
    parent_publication:input.parent_publication,
    source,native,Owner:owner,
    complete_parent_API:input.complete_parent_API,parent_API_identity:U.identity(input.complete_parent_API),
    current_API_identity:U.identity(input.complete_current_API),
    complete_API_edits:input.complete_API_edits,
    complete_parent_profile:input.complete_parent_profile,parent_profile_identity:U.identity(input.complete_parent_profile),
    complete_current_profile:input.complete_current_profile,current_profile_identity:U.identity(input.complete_current_profile),
    complete_parent_fixture:input.complete_parent_fixture,parent_fixture_identity:U.identity(input.complete_parent_fixture),
    current_fixture_identity:U.identity(input.complete_current_fixture),
    baseline_fixture_identity:input.baseline_fixture_identity,
    complete_added_case_names:current.cases.slice(32).map(x=>x.name),
    complete_added_host_boundaries:current.host_rejections.slice(16),
    original_population:{cases:32,actions:408,captures:220,host_rejections:16,baseline_cases:8},
    current_population:{cases:40,actions:508,captures:277,host_rejections:18,baseline_cases:8},
    complete_current_HIA_source:{
      source,native,Owner:owner,source_plan:input.source_plan,
      complete_module_origins:input.complete_module_origins,
      complete_selected_route_bodies:selected,complete_additional_bodies:extras,
      complete_forward_route:ordered,complete_direct_edges:edges,
      selected_body_count:Object.keys(all).length,
      direct_successors_not_expanded:[...new Set(Object.values(all).flatMap(x=>x.callees).filter(x=>!all[x]))].sort(),
      public_request:[3,6],created_graph_kind:6,element_sign_mask:2147483648,
      actual_forward:"trans64_2448_previous_unary dtype0 operation6 -> native_f32_negative_preserve",
      backward:"partial_apply_node_gradient kind6 -> back_unary -> negf(upstream) -> gadd",
      first_incoming_contribution:"incoming_gadd uses the existing element mask to store the first word directly",
      gradient_binding:"unchanged retained_apply and canonical public91/92",
      complete_transitive_closure_reproved:false,original_HIA_modified:false
    },
    domain:{dtype:"F32",ranks:[0,1,2,3,4],first_order_only:true,public_methods:["neg","__neg__"],
      operation6_output_becomes_matmul_operand:false,operation6_output_becomes_retain_grad_target:false,
      old_matmul_retained_output_may_feed_neg:true,Python_numerical_or_gradient_fallback:false},
    exact_values_and_zero_signs_required:true,actual_values_normalized:false,
    all_prior_Tensor_and_Runtime_methods_byte_identical:true,all_original32_cases_and8_baseline_unchanged:true,
    native_executed:false,Torch_executed:false,CPython_executed:false,numeric_qualified:false,full_frontend_qualified:false
  };
  return JSON.stringify(result,null,2)+"\n";
}