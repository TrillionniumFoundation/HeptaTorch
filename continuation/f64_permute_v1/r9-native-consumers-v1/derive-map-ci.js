// Canonical map/config/workflow successor; receives only actual source-derived identities.
function createJointNativeMapDeriver(D) {
  "use strict";
  const {copy,equal,encode,full,jsonFile,textFile}=D;
  function need(ok,message){if(!ok)throw Error(message);}
  function deriveMap(B,X,C) {
    const M=JSON.parse(full(B.sourceMap,"current source/native map"));
    const S0=JSON.parse(full(B.source,"parent SOURCE")),S=JSON.parse(full(X.source,"new SOURCE"));
    const N=JSON.parse(C.native.raw),old=copy(M),files=C.out,rows=S.complete_units;
    M.source=copy(S.source);M.source_identity=copy(S.complete_source_identity);
    M.source_contract=copy(X.source.pin);M.source_checker=copy(X.checker.pin);
    M.native_contract=copy(C.native.pin);M.source_interface=copy(S.source_interface);
    M.manifest=copy(S.manifest);M.reconstruction=copy(S.aggregate_reconstruction);
    M.plan_manifest=copy(S.complete_plan_manifest);M.plan_logical_identity=copy(S.complete_plan_identity);
    M.lineage=copy(S.lineage);M.lineage_controls=copy(S.lineage_controls);M.typed_calls=copy(S.typed_calls);
    M.view44_placement_component=copy(S.canonical_component);M.view44_profile=copy(S.view44_profile);
    M.complete_counts=copy(S.complete_counts);M.qualification_only_counts=copy(S.qualification_only_counts);
    M.complete_current_source_population=copy(S.complete_counts);M.source_population=copy(N.source_population);
    M.complete_source_inverse_layers=copy(S.complete_inverse_layers);M.packing_strategy=copy(S.packing_strategy);
    M.changed_units=S.packing_strategy.changed_units.map(name=>{const r=rows.find(x=>x.name===name);need(r,"actual changed unit "+name);return copy(r);});
    M.consumer_checker=copy(C.consumer.pin);
    M.current_whole_body_migrations=copy(S.packing_strategy.complete_function_moves);
    for(const role of Object.keys(M.native_files)){
      if(files[role])M.native_files[role]=copy(files[role].pin);
      need(M.native_files[role].path===old.native_files[role].path,"canonical native body path "+role);
    }
    M.supplementary_compile_unit49=copy(files["compile_unit49.py"].pin);
    for(const k of X.metadata_fields||[]){need(k in S,"actual current metadata "+k);M[k]=copy(S[k]);}
    M.previous_view_audit_scratch_delta=copy(old.current_corrective_delta);
    M.current_corrective_delta=copy(X.current_delta);
    M.current_corrective_delta.old_image_qualification_transferred=false;
    M.current_corrective_delta.actual_native=false;
    M.previous_consumer_inverse_census_correction=copy(old.consumer_inverse_census_correction);
    M.consumer_inverse_census_correction={
      before_map:copy(B.sourceMap.pin),complete_actual_census:copy(S.complete_inverse_layers.current_to4005_scalar),
      strict_consumer:copy(C.consumer.pin),complete_delta:copy(X.consumerEvidence.pin),
      source_and_native_contracts_unchanged:false,qualification_granted:false
    };
    M.previous_consumer_call_census_correction=copy(old.consumer_call_census_correction);
    M.consumer_call_census_correction={
      before_consumer:copy(B.files["check_consumers.py"].pin),before_map:copy(B.sourceMap.pin),
      complete_literal_inverse:copy(X.consumerEvidence.pin),fixed_actual_source:copy(X.source.pin),
      exact_actual_main:copy(S.complete_counts),exact_actual_probe:copy(S.qualification_only_counts),
      strict_consumer:copy(C.consumer.pin),complete_actual_inverse_census:copy(S.complete_inverse_layers.current_to4005_scalar),
      full_packing_equality_and_hard_limits_unchanged:true,qualification_granted:false,actual_CPython:false,actual_native:false
    };
    M.interfaces.activation.immutable_template=copy(C.native.pin);
    for(const role of ["prepare","consumer_SOURCE"]){
      const argv=M.interfaces[role].argv;need(argv[0]==="--contract-sha256"&&argv[1]===B.native.pin.sha256,"original native CLI");
      argv[1]=C.native.pin.sha256;
    }
    M.interfaces.native_common.identity=copy(M.native_files["common.py"]);
    const pair=(role,before,after)=>({role,before:copy(before),after:copy(after)});
    M.canonical_before_after_bindings=[
      pair("SOURCE contract",B.source.pin,X.source.pin),
      pair("SOURCE checker",old.source_checker,X.checker.pin),
      pair("native contract",B.native.pin,C.native.pin),
      pair("lineage",old.lineage,S.lineage),
      pair("source interface",old.source_interface,S.source_interface),
      ...C.files.filter(o=>o.role.endsWith(".py")).map(o=>pair(o.role,o.derivation.before,o.pin))
    ];
    need(equal(M.original_regression_population,old.original_regression_population)&&equal(M.unchanged_limits,old.unchanged_limits),"all original native populations and limits retained");
    need(M.source_only===true&&M.actual_native===false&&M.old_image_qualification_transferred===false,"map is SOURCE only");
    return jsonFile(B.sourceMap,M,"source/native consumer map");
  }
  function deriveCI(B,X,C,map) {
    const S=JSON.parse(X.source.raw),S0=JSON.parse(B.source.raw);
    const oldFresh=JSON.parse(full(B.fresh,"current fresh config")),oldWork=JSON.parse(full(B.workspace,"current workspace config"));
    const fresh=copy(oldFresh),work=copy(oldWork),out=C.out;
    function update(c,isWorkspace) {
      c.candidate_source=copy(S.source);c.native_template=copy(C.native.pin);
      c.source_contract=copy(X.source.pin);c.source_checker=copy(X.checker.pin);
      c.consumer_checker=copy(C.consumer.pin);c.consumer_map=copy(map.pin);
      c.controller=copy(out["toolchain.py"].pin);
      c.activation_controls=copy(out[isWorkspace?"activation_workspace_controls.py":"activation_controls.py"].pin);
      c.activation_controller=copy(out[isWorkspace?"activate_source_workspace.py":"activate_source.py"].pin);
      c.unit49_diagnostic=copy(out["compile_unit49.py"].pin);c.view44_placement_component=copy(S.canonical_component);
      need(equal(c.pure_math_component,S.pure_math_component)&&equal(S.pure_math_group_revision,S0.pure_math_group_revision),"complete earlier six-function relocation history preserved");
      need(equal(c.parameter_reply_component,S.parameter_reply_component)&&
        equal(S.parameter_reply_revision,S0.parameter_reply_revision),"complete R7 Parameter history preserved");
      need(equal(c.view_audit_scratch_component,S.view_audit_scratch_component)&&equal(S.view_audit_scratch_revision,S0.view_audit_scratch_revision),"complete actual R8 audit history preserved");
      c.fixed_source_parents.permute_source_parent_publication=X.parent_publication;
      need(X.parent_publication===S.permute_revision.parent_source_publication,"exact immutable R8 SOURCE snapshot parent");
      c.permute_component=copy(X.permuteComponent.pin);
      // The complete source contract and consumer map already bind joint provenance; keep configs compact.
      need(c.actual_compiler===false&&c.actual_native===false&&c.application_image===null,"config unexecuted");
      need(c.workflow_name===oldFresh.workflow_name&&c.repository===oldFresh.repository,"exact existing workflow identity");
      need(equal(c.runtime_builder_sources,oldFresh.runtime_builder_sources)&&equal(c.repository_sources,oldFresh.repository_sources)&&equal(c.native_tools,oldFresh.native_tools),"original compiler and all fresh inputs");
    }
    update(fresh,false);const F=jsonFile(B.fresh,fresh,"fresh toolchain contract");
    update(work,true);work.original_fresh_toolchain_contract=copy(F.pin);
    const W=jsonFile(B.workspace,work,"workspace toolchain contract");
    const oldWF=full(B.workflow,"current standalone native workflow");
    const oldMap=JSON.parse(B.sourceMap.raw);
    const substitutions=[
      {label:"fresh toolchain config",before:B.fresh.pin.sha256,after:F.pin.sha256,count:8},
      {label:"activation controller",before:B.files["activate_source.py"].pin.sha256,after:out["activate_source.py"].pin.sha256,count:1},
      {label:"exact native template",before:B.native.pin.sha256,after:C.native.pin.sha256,count:3},
      {label:"exact source/native map",before:B.sourceMap.pin.sha256,after:map.pin.sha256,count:1},
      {label:"exact SOURCE contract",before:B.source.pin.sha256,after:X.source.pin.sha256,count:1},
      {label:"exact SOURCE checker",before:oldMap.source_checker.sha256,after:X.checker.pin.sha256,count:1},
      {label:"exact cumulative strict consumer",before:oldMap.consumer_checker.sha256,after:C.consumer.pin.sha256,count:1},
      {label:"same finite activation controls with current common identity",before:B.files["activation_controls.py"].pin.sha256,after:out["activation_controls.py"].pin.sha256,count:1},
      {label:"same original toolchain with current common identity",before:B.files["toolchain.py"].pin.sha256,after:out["toolchain.py"].pin.sha256,count:1},
      {label:"same unit49 diagnostic with exact current common identity",before:B.files["compile_unit49.py"].pin.sha256,after:out["compile_unit49.py"].pin.sha256,count:2}
    ];
    const constructor=X.composition_input_path;
    need(typeof constructor==="string"&&constructor.startsWith("continuation/")&&!constructor.includes("\n"),"actual joint composition input trigger");
    if(!oldWF.split("\n").some(line=>line.trim()==="- "+constructor)){
      const anchor="      - reports/public_tensor_optimizer_main3908_v1/source-state-v4/complete-original-state-contract-functions.json";
      substitutions.push({label:"exact current composition dependency trigger",before:anchor,after:"      - "+constructor+"\n"+anchor,count:1});
    }
    const workflow=textFile(B.workflow,substitutions,"standalone14 workflow");
    need((workflow.raw.match(/^      - name:/gm)||[]).length===14,"original fourteen steps retained");
    need((workflow.raw.match(/^        run: \|/gm)||[]).length===11,"original eleven shell scalars retained");
    need(workflow.raw.includes("cancel-in-progress: false")&&workflow.raw.includes("timeout-minutes: 360"),"original concurrency and process envelope");
    const ci=JSON.parse(full(B.ciMap,"current CI interface")),oldCI=copy(ci);
    ci.source_native_map=copy(map.pin);ci.standalone_workflow=copy(workflow.pin);
    ci.combined_workflow.activation_config=copy(W.pin);ci.combined_workflow.toolchain_phases_config=copy(F.pin);
    for(const role of Object.keys(ci.files))if(out[role])ci.files[role]=copy(out[role].pin);
    ci.files["activate_source.py"]=copy(out["activate_source.py"].pin);
    ci.files["activate_source_workspace.py"]=copy(out["activate_source_workspace.py"].pin);
    ci.files["compile_unit49.py"]=copy(out["compile_unit49.py"].pin);
    ci.files["toolchain-contract.json"]=copy(F.pin);ci.files["toolchain-workspace-contract.json"]=copy(W.pin);
    ci.qualification.immutable_native_template=copy(C.native.pin);
    ci.compiler_and_native_order=ci.compiler_and_native_order.map(x=>x==="current-forward-admission-unit49-only-diagnostic"?"current-MSE-binary-composition-unit49-only-diagnostic":x);
    ci.diagnostic_scope.source="exact current MSE binary-composition unit49; every other changed unit is compiled by both complete cold builds";
    ci.diagnostic_scope.unit=copy(out["compile_unit49.py"].pin);
    ci.diagnostic_scope.complete_source_unit=copy(S.complete_units.find(r=>r.name==="main_callforward_3908_v1_49"));
    ci.corrective_scope={
      source:copy(S.complete_source_identity),immediate_changed_units:copy(X.current_delta.changed_units.map(r=>typeof r==="string"?r:r.name)),
      all_original_64_native_gates_retained:true,original_unit49_diagnostic_is_unchanged:true,
      original_unit49_HIA_is_unchanged:true,unit49_diagnostic_changes_only_common_identity:false,
      complete_unchanged_functions:4027,complete_changed_functions:copy(S.permute_revision.replacement_names),
      all_original_call_targets_and_multiplicities_preserved:false,new_call_sites:41,new_external_call_sites:37,
      new_whole_body_moves:0,whole_unchanged_units:61,
      Parameter_reply_and_retained_Saved_history_preserved:true,
      diagnostic_algorithm_and_supervision_unchanged:true,new_bound_unit49_diagnostic_actual_execution:false,
      only_unit49_isolated_compile_claimed:true,full64_two_cold_required:true,old_image_qualification_transferred:false
    };
    need(equal(ci.independent_workflow,oldCI.independent_workflow)&&equal(ci.outputs,oldCI.outputs),"all original process and failure outputs retained");
    need(workflow.raw.includes("/tools/")&&workflow.raw.includes("/continuation/")&&
      S.pure_math_component.path.startsWith("tools/current_runtime/")&&S.parameter_reply_component.path.startsWith("tools/current_runtime/")&&
      X.auditComponent.pin.path.startsWith("tools/current_runtime/")&&X.permuteComponent.pin.path.startsWith("continuation/")&&
      workflow.raw.includes("len(rows) == len({pin[\"path\"] for pin in rows}) == 23"),"all new authored SOURCE dependencies are checked out; exact23 Python compile population retained");
    const CI=jsonFile(B.ciMap,ci,"native CI integration");
    return {fresh:F,workspace:W,workflow,ciMap:CI,files:[F,W,workflow,CI],actual_native:false,ref_write:false};
  }
  return {deriveMap,deriveCI};
}
