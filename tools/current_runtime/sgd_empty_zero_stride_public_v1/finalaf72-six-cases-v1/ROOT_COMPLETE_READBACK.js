(function(read,B,spec){
 let assertions=0;const need=(x,m)=>{assertions++;if(!x)throw Error(m);},cases=[];
 for(const row of spec){
  const reportRaw=read(row.report),terminalRaw=read(row.terminal);
  for(const [raw,p]of [[reportRaw,row.report],[terminalRaw,row.terminal]]){const q=B.pin(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256,"whole fixed body");}
  const r=JSON.parse(reportRaw),t=JSON.parse(terminalRaw);
  need(r.case===row.case&&t.case===row.case,"case identity");
  need(r.status==="PASS_SEVEN_PUBLIC_FRAMES_ALL66_TORCH_METADATA_AND_EXACT_REFUSAL","actual behavioral status");
  need(t.exit_code===0&&t.child_reaped&&t.stdout_EOF&&t.stderr_EOF&&t.stderr.bytes===0&&t.process_group_gone&&!t.outer_timeout,"actual bounded terminal");
  need(t.report.bytes===row.report.bytes&&t.report.sha256===row.report.sha256,"terminal bound to whole report");
  need(r.source_before.bytes===15674964&&r.source_before.sha256==="6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd","exact original runtime");
  need(r.source_after.bytes===15733074&&r.source_after.sha256==="af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129","exact compact runtime");
  need(r.program.bytes===t.worker.bytes&&r.program.sha256===t.worker.sha256&&r.program.sha256==="694646fcbe0e303420b896550e5a0ebec580a8dc74c9cc77e5ecaadcbf51fbc2","same exact worker");
  need(r.frames.length===7,"seven actual public stages");
  need(JSON.stringify(r.complete_composition)===JSON.stringify({dead_parameter_functions:12,final_SGD_replacements:8,new_functions:41,original_public_fixes:2,total_scalar_functions:85,total_scalar_operations_removed:263,whole_aggregate_equal:true}),"entire original-to-final composition relation");
  const labels=["original-backward","original-sgd","candidate-backward","candidate-repeat-backward","candidate-sgd","original-invalid-seed","candidate-invalid-seed"];
  r.frames.forEach((f,i)=>{need(f.label===labels[i]&&f.result===64&&f.exception===null&&f.status===(i<5?0:7)&&f.source_status===f.status,"actual public ABI result "+i);need(f.steps<=20000000&&f.steps>0,"fixed original VM budget");});
  need(JSON.stringify(r.frames[5].all_after)===JSON.stringify(r.frames[6].all_after)&&JSON.stringify(r.frames[5].calls)===JSON.stringify(r.frames[6].calls),"all invalid-seed buffer identities and calls equal");
  need(r.comparisons.length===66&&r.comparisons.every(x=>x.equal===true&&JSON.stringify(x.actual)===JSON.stringify(x.expected)),"all66 complete reported reference comparisons");
  need(JSON.stringify(r.baseline_mismatches.map(x=>x.field))===JSON.stringify(["after_backward/gradient/stride","after_sgd/gradient/stride"])&&r.baseline_mismatches.every(x=>x.equal===false),"original two actual stride mismatches retained");
  need(r.fixed_actual_Torch_reference.bytes===109137&&r.fixed_actual_Torch_reference.sha256==="b5346e169f5edaaca603d00225aef6c429a8fbef95f728e9b52e454e61b43afc","fixed actual Torch reference body identity");
  const a=r.snapshots["candidate-after-backward"],repeat=JSON.parse(JSON.stringify(a));repeat.tensors.gradient.version+=1;
  need(JSON.stringify(repeat)===JSON.stringify(r.snapshots["candidate-after-repeat"])&&a.gradient_node===r.snapshots["candidate-after-sgd"].gradient_node,"repeat increments only gradient version and SGD retains node");
  need(r.observed_limits.nice===19&&JSON.stringify(r.observed_limits.CPU)==="[90,90]"&&JSON.stringify(r.observed_limits.AS)==="[2147483648,2147483648]","original process limits");
  need(r.cpu_seconds<=90&&r.elapsed_seconds<=120&&t.child_CPU_seconds<=90&&t.outer_elapsed_seconds<=150&&r.observed_resource_within_original_limits===true,"actual elapsed and CPU bounds");
  need(!r.Torch_reexecuted&&!r.native_executed&&!r.Owner_transaction_host_executed&&!r.aggregate_cgroup_qualified&&!r.Core_grant&&r.full_SOURCE_admission===null&&!r.old_lost_execution_identity_inherited,"explicit noninherited scope");
  cases.push({case:row.case,fixture:r.fixture,frames:7,reference_comparisons:66,cpu_seconds:r.cpu_seconds,wall_seconds:r.elapsed_seconds,complete_source_closures:r.complete_source_closures,report:row.report,terminal:row.terminal});
 }
 need(cases.length===6&&new Set(cases.map(x=>x.case)).size===6,"all6 unique cases");
 return{schema:"heptatorch.finalaf72.six-public-cases.root-readback.v1",status:"PASS_ALL6_ACTUAL_CASES_42_PUBLIC_FRAMES_396_REFERENCE_COMPARISONS",assertions,cases,scope:{native_application:false,new_Torch_run:false,aggregate_cgroup:false,full_SOURCE:null,Core:false},retained_unknown_original_session:73391};
})
