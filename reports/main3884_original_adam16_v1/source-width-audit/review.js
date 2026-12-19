function reviewAdamDefaultStepWidthSource(I,U){
 const checks=[];function ok(v,label){if(!v)throw Error(label);checks.push({label,ok:true});}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),old=I.complete_c55d_functions,now=I.complete_main3884_functions;
 const src=(m,n)=>m[n].complete_source;
 for(const [side,group] of [["c55d",old],["3884",now]])for(const [name,row]of Object.entries(group)){
   ok(row.name===name,side+" name "+name);ok(same(U.identity(row.complete_source),row.identity),side+" full identity "+name);
   ok(row.complete_source.startsWith("fn "+name+"(")&&row.complete_source.endsWith("\nend\n"),side+" entire definition "+name);
   ok(Number.isInteger(row.byte_offset)&&row.byte_offset>=0,side+" exact published unit offset "+name);
 }
 ok(Object.keys(old).length===51&&Object.keys(now).length===59,"finite complete source population 51 and59");
 const changed=["owned_adam_new_step","owned_adam_step_exponent","owned_adam_apply","owned_adam_initialize","owned_amsgrad_initialize4","owned_amsgrad_audit_state3","owned_amsgrad_audit_state4","owned_amsgrad_element","owned_adam_step","owned_adam_command"];
 for(const name of Object.keys(old))ok((src(old,name)!==src(now,name))===changed.includes(name),"complete same/different classification "+name);
 function alias(a,b){ok(src(old,a).replace("fn "+a+"(","fn "+b+"(")===src(now,b),"entire original body preserved by single header rename "+a+" -> "+b);}
 alias("owned_adam_step_exponent","adam_default_previous_step_exponent");alias("owned_amsgrad_element","adam_f64_previous_amsgrad_element");
 alias("owned_adam_step","adam_scalar64_previous_owned_adam_step");alias("owned_adam_command","adam_scalar64_previous_owned_adam_command");
 const lock=JSON.parse(I.complete_donor_lock.raw),donor=I.complete_donor_sources;
 for(const name of ["owned_adam_new_step","owned_adam_step_exponent","owned_adam_apply"]){
   const p="changed/"+name+".hepta",d=donor[p];
   ok(same(U.identity(d.raw),lock.files[p]),"entire published3695 donor "+p);
   ok(d.raw===src(now,name),"current3884 already contains exact3695 implementation "+name);
   ok(same(old[name].identity,lock.files["original/"+name+".hepta"]),"c55d exact original3695 input "+name);
 }
 const helperNames=["adam_default_previous_step_exponent","adam_default_f64_step_exponent","adam_default_increment_step"];
 ok(helperNames.map(n=>src(now,n)).join("")===donor["helpers.hepta"].raw,"all three exact donor helpers in declared order");
 ok(same(U.identity(donor["helpers.hepta"].raw),lock.files["helpers.hepta"]),"entire helper source identity");
 ok(src(old,"owned_rmsprop_default_new_step").replace("fn owned_rmsprop_default_new_step(","fn owned_adam_new_step(")===src(now,"owned_adam_new_step"),"current Adam construction equals existing default-aware RMSprop constructor");
 const oldIncrement='  v134:u64 = call(v119,v126,v133) {"function":"taddr"}\n  v135:u64 = call(v119,v126,v133) {"function":"tget"}\n  v136:u64 = const() {"value":1065353216}\n  v137:u64 = call(v135,v136) {"function":"addf"}\n  v138:u64 = call(v119,v134,v137) {"function":"put4"}';
 const newIncrement='  v138:u64 = call(v119,v126) {"function":"adam_default_increment_step"}';
 ok(src(old,"owned_adam_apply").split(oldIncrement).length===2,"one original F32 increment block");
 ok(src(old,"owned_adam_apply").replace(oldIncrement,newIncrement)===src(now,"owned_adam_apply"),"complete apply replacement only increment block");
 ok(src(now,"owned_adam_apply").replace(newIncrement,oldIncrement)===src(old,"owned_adam_apply"),"whole apply inverse");
 for(const name of ["owned_adam_initialize","owned_amsgrad_initialize4"]){
   const count=name==="owned_adam_initialize"?2:3;
   ok(src(old,name).split('"function":"owned_adam_new_moment"').length===count+1,"original exact moment call population "+name);
   ok(src(old,name).replaceAll('"function":"owned_adam_new_moment"','"function":"owned_rmsprop_parameter_moment"')===src(now,name),"complete initialization changes only moment dtype dispatcher "+name);
 }
 function block(s,name){const a=s.indexOf("\nblock "+name+"("),b=s.indexOf("\nblock ",a+1);ok(a>=0&&b>a,"complete block extraction "+name);return s.slice(a,b);}
 for(const name of ["owned_amsgrad_audit_state3","owned_amsgrad_audit_state4"]){
   const a=block(src(old,name),"b34"),b=block(src(now,name),"b34");
   ok(src(old,name).replace(a,b)===src(now,name),"audit only b34 differs "+name);
   ok(src(now,name).replace(b,a)===src(old,name),"audit complete inverse "+name);
   for(const term of ['"function":"optimizer_audit_reference"','"function":"tensor_dtype"','"function":"runtime_default_scalar_dtype_valid"','compare.eq(v357,v363)','select(is_step,scalar_matches,moment_matches)','bool.or(inherited_bad,dtype_bad)'])ok(b.includes(term),"audit dtype validation retains original reference failure "+name+" "+term);
   ok(!b.includes("runtime_default_scalar_dtype_get"),"existing step dtype not compared with ambient setting "+name);
 }
 const links=[
 ["owned_adam_new_step","runtime_default_scalar_dtype_get"],["owned_adam_new_step","typed_descriptor"],["owned_adam_new_step","private_tensor_retain"],
 ["private_tensor_retain","private_tensor"],["private_tensor","owned_rankn_adam_previous_private_tensor"],
 ["owned_rankn_adam_previous_private_tensor","typedview2765_previous_private_tensor"],
 ["typedview2765_previous_private_tensor","typedclone2711_previous_private_tensor"],
 ["typedclone2711_previous_private_tensor","rankn_clone_ad_previous_private_tensor"],
 ["rankn_clone_ad_previous_private_tensor","strided60015_previous_private_tensor"],
 ["strided60015_previous_private_tensor","ua2019_private_tensor"],["strided60015_previous_private_tensor","ua2077_private_tensor"],
 ["ua2019_private_tensor","rankn_previous_private_tensor"],["ua2077_private_tensor","typed_autograd217_previous_private_tensor"],
 ["typed_autograd217_previous_private_tensor","rankn_previous_private_tensor"],
 ["optimizer_audit_reference","private_tensor"],["owned_adam_step_exponent","tensor_dtype"],
 ["owned_adam_step_exponent","adam_default_previous_step_exponent"],["owned_adam_step_exponent","adam_default_f64_step_exponent"],
 ["adam_default_f64_step_exponent","rmsprop_math_load_le"],["adam_default_f64_step_exponent","rmsprop_math_step_word"],
 ["adam_default_increment_step","tensor_dtype"],["adam_default_increment_step","rmsprop_math_load_le"],
 ["adam_default_increment_step","rmsprop_math_step_word"],["adam_default_increment_step","rmsprop_math_store_le"],
 ["rmsprop_math_step_word","add64"],["taddr","dtype_width"],["tget","dtype_width"],
 ["owned_adam_command","adam_scalar64_previous_owned_adam_command"],["owned_adam_step","adam_scalar64_previous_owned_adam_step"],
 ["owned_amsgrad_element","adam_f64_previous_amsgrad_element"]
 ];
 for(const [a,b]of links)ok(src(now,a).includes('"function":"'+b+'"'),"exact retained source call "+a+" -> "+b);
 for(const name of ["ua2019_private_tensor","typed_autograd217_previous_private_tensor"])ok(!/tensor_dtype|dtype_width/.test(src(now,name))&&src(now,name).includes('"value":4'),"plain scalar private route uses rank bound without F32-only test "+name);
 ok(src(old,"descriptor").includes('"function":"typed_descriptor"')&&src(old,"descriptor").includes('{"value":0}'),"c55d generic descriptor remains explicit F32");
 ok(src(now,"runtime_default_scalar_dtype_valid").includes('{"value":0}')&&src(now,"runtime_default_scalar_dtype_valid").includes('{"value":4}')&&src(now,"runtime_default_scalar_dtype_valid").includes("bool.or(f32,f64)"),"exact valid stored step dtypes zero and four");
 ok(src(now,"adam_default_increment_step").includes('eight:u64 = const() {"value":8}')&&src(now,"adam_default_increment_step").includes('"function":"put4"'),"full stored-dtype four-byte/eight-byte increment branches retained");
 ok(src(now,"adam_default_f64_step_exponent").includes('{"value":52}')&&src(now,"adam_default_f64_step_exponent").includes('{"value":2047}')&&src(now,"adam_default_f64_step_exponent").includes('{"value":1054}'),"full binary64 exponent decomposition and original integer domain");
 for(const name of ["owned_adam_element","owned_amsgrad_element4","owned_adam_config","owned_adam_versions_ready","owned_amsgrad_versions"])ok(src(old,name)===src(now,name),"recent F32 arithmetic/order and original version guard remain exact "+name);
 const a=I.complete_actual_diagnostic;
 ok(same(U.identity(I.complete_actual_diagnostic_raw),{bytes:I.actual_diagnostic_identity.bytes,sha256:I.actual_diagnostic_identity.sha256})&&same(JSON.parse(I.complete_actual_diagnostic_raw),a),"entire original actual diagnostic bytes and parsed value");
 ok(a.original_application_source.sha256==="c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53","actual A01 source bound");
 ok(a.all120_native_responses_error0===true&&a.actual_HIA_STEP_rejected===false,"actual120 native responses/STEP success distinguished from observer failure");
 ok(a.actual_step.dtype==="0"&&a.actual_step.element_size==="4"&&a.actual_step.logical_hex==="0000803f"&&a.original_expected_step.dtype===4,"actual scalar F32 one versus original F64 expectation preserved");
 ok(a.original_FAILURE_preserved===true&&a.assertion_components.dtype_equal===false&&a.assertion_components.shape_equal===true&&a.assertion_components.numel_equal===true,"only demonstrated original dtype assertion rejected");
 const plan=JSON.parse(I.complete_original_cases);
 ok(plan.cases.length===16&&plan.expected_case_count===16&&plan.expected_cycle_count===128&&plan.expected_snapshot_count===3104,"all original16 population");
 ok(plan.cases.every(c=>c.parameters.every(p=>p.dtype===0)),"old16 parameters allF32 independent of step dtype");
 ok(plan.comparison.f32_tolerance===0&&plan.comparison.f64_tolerance===0&&plan.comparison.signed_zero_exact===true,"original exact word and signed-zero policy remains");
 return {schema:"heptatorch.adam-default-step.c55d-to3884.finite-full-source-review.v1",status:"PASS_SOURCE_COMPARISON_ONLY",check_count:checks.length,checks,
  complete_changed_shared_functions:changed,complete_source_counts:{c55d:51,current3884:59},original_case_file:U.identity(I.complete_original_cases),
  complete_actual_diagnostic:I.actual_diagnostic_identity,source:I.source_identities,
  confirmed_c55d_creation_failure:"owned_adam_new_step calls descriptor with dtype0; public default4 does not reach this constructor.",
  confirmed_current_source_fix:"Current3884 already contains the exact three3695 replacements and three helpers. F32 parameter arithmetic and order remain exact; stored step dtype selects complete32/64-bit exponent and update paths.",
  finite_private_and_audit_scope:"The selected complete private/reference chain admits an ordinary valid rank0 F64 step; both complete audits retain reference/alias/liveness gates and accept stored step dtype0 or4, with parameter-matching moment dtypes.",
  no_new_HIA_patch_required_for_this_observed_creation_path:true,all_original_case_expectations_preserved:true,
  actual_new16_on3884_execution:false,actual_new16_on3884_qualification:"PENDING",HIA_or_Python_execution:false,whole_transitive_graph_claimed:false};
}
