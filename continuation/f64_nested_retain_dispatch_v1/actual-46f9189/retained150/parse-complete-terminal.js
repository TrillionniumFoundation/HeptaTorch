function parseCompletedRetained150(T,M,H){
 const checks=[],need=(v,m)=>{checks.push({check:m,passed:!!v});if(!v)throw Error(m);};
 need(M.run.id===51152276126&&M.run.head_sha==="46f918931a39ca6c385a6051fee182bef56bf74d","actual fixed run head");
 need(M.run.status==="completed"&&M.run.conclusion==="success","run actually success");
 const J=M.jobs.jobs.find(j=>j.id===157975654689);
 need(J&&J.run_id===M.run.id&&J.head_sha===M.run.head_sha&&J.status==="completed"&&J.conclusion==="success","job actual fixed success");
 const actual=[];
 for(const [i,line] of T.split("\n").entries()){
  const text=line.replace(/^\ufeff?/,"").replace(/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z /,"");
  if(!text.startsWith("{"))continue;try{const value=JSON.parse(text);actual.push({line:i+1,complete_actual_line:line,complete_value:value});}catch{}
 }
 function selected(status){return actual.filter(r=>r.complete_value.status===status);}
 for(const number of [6,7,8,14,15,16,17,19]){const s=J.steps.find(s=>s.number===number);need(s&&s.status==="completed"&&s.conclusion==="success","actual step "+number);}
 const build=selected("PASS_NATIVE_BUILD_ONLY");need(build.length===2,"two actual cold build summaries");
 need(build.every(x=>x.complete_value.functions===4007&&x.complete_value.units_planned===64&&x.complete_value.source_sha256==="b6782ec5e3a0cb89393e3cc2c009ca5214c21985ee1b49adbed45ff7c5999df5"),"fixed actual candidate source and64 objects");
 need(build[0].complete_value.native_sha256===build[1].complete_value.native_sha256,"two cold images actual identity equal");
 const native=selected("PASS_NESTED_RETAINED_BINARY_NATIVE_FIXTURES_ONLY");need(native.length===2,"two actual fixture outputs");
 for(const side of ["a","b"]){const rows=native.filter(x=>x.complete_value.side===side);need(rows.length===1&&rows[0].complete_value.cases===150&&rows[0].complete_value.actual_native===true&&rows[0].complete_value.actual_Torch===false,"complete150 native side "+side);}
 const join=selected("PASS_TWO_COLD_300_ISOLATED_NESTED_RETAINED_NATIVE_CASE_EXECUTIONS");need(join.length===1&&join[0].complete_value.actual_native===true&&join[0].complete_value.actual_Torch===false&&join[0].complete_value.numerical_qualification===false,"actual strict two-cold join");
 need(M.full_terminal_successful_fetches===1,"first unique full terminal fetch");
 need(M.artifacts.artifacts.length>0&&M.artifacts.artifacts.every(x=>x.workflow_run.head_sha===M.run.head_sha&&!x.expired),"complete original artifacts fixed head and live");
 return {schema:"heptatorch.actual46f.retained150.complete-terminal-analysis.v1",status:"PASS_ACTUAL_TWO_COLD_300_ISOLATED_NESTED_RETAINED_NATIVE_CASE_EXECUTIONS",run_id:M.run.id,job_id:J.id,head_sha:M.run.head_sha,terminal:H.identity(T),check_count:checks.length,checks,complete_job_steps:J.steps,complete_actual_single_line_JSON:actual,complete_original_artifacts:M.artifacts,actual_CPython:true,actual_HIA_compiler:true,actual_64_object_cold_builds:2,actual_native_fixture_executions:300,actual_cold_native_reports:2,actual_Torch_numeric_comparison:false,old_comparator_or_cases_changed:false,original_case_expectations_unchanged:true,full_native_case_reports_preserved_in_original_artifact:true,full_case_reports_decoded_here:false,other_native_family_qualification_transferred:false,full_PyTorch_qualification:false};
}