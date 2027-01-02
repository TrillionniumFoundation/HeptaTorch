function review(kind){
 const C=eval(load("source:codec:raw")),diff=eval("("+load("r71:typed-original-differences-function")+")"),need=(v,m)=>{if(!v)throw Error(m);},typed=s=>JSON.parse(s,(k,v,c)=>typeof v==="number"?{__json_number__:c.source}:v);
 const clone=kind==="clone",key=clone?"r76:clone-a834":"r76:mean-a834",a=load(key+"-report"),b=load(clone?"r74:clone-reference-report":"r76:mean12-reference"),tr=load(key+"-terminal"),r=JSON.parse(a.raw),rt=typed(a.raw),ref=JSON.parse(b.raw),rf=typed(b.raw),term=JSON.parse(tr.raw),n=clone?44:12,complete=clone?132:94,passed=clone?44:11,inputs=clone?346:348;
 need(r.completed_cases===n&&r.passed_cases===passed&&r.completed_stages===complete&&ref.completed_cases===n&&ref.passed_cases===n&&ref.completed_stages===(clone?132:96),"exact frozen cohorts");
 need(r.status===(clone?"PASS_COMPLETE_NATIVE_CLONE_COHORT":"FAIL_COMPLETE_NATIVE_MEAN_BACKWARD_COHORT"),"original application status");
 need(rt.input_bindings_before.length===inputs&&diff(rt.input_bindings_before,rt.input_bindings_after).length===0,"all whole inputs unchanged");
 const rows=[];let stages=0;for(let i=0;i<n;i++){const x=r.cases[i],y=rt.cases[i],z=rf.cases[i],fail=!clone&&i===4;
 need(x.case===i+(clone?1:0)&&diff(y.spec,z.spec).length===0,"unchanged frozen case "+i);
 need(x.stages.length===(clone?3:fail?6:8)&&x.finish_ok===!fail,"original case completion "+i);
 const comparisons=[];for(let j=0;j<x.stages.length;j++){const d=diff(y.stages[j],z.stages[j]);need(d.length===0,"typed observation mismatch "+i+"/"+j);need(x.comparisons[j].differences.length===0,"saved comparison mismatch");comparisons.push({stage:x.stages[j].label,differences:0});stages++;}
 rows.push({case:x.case,status:x.status,complete_stages:x.stages.length,finished:x.finish_ok,observations:comparisons});
 }
 need(stages===complete&&term.exit_code===(clone?0:1)&&term.stdout_EOF&&term.stderr_EOF&&term.cleanup_complete&&term.all_owned_process_identities_gone&&!term.timed_out&&term.retry_count===0&&r.final_children.length===0,"complete original terminal");
 need(term.whole_request_after_equal&&term.whole_worker_after_equal&&term.whole_supervisor_after_equal&&term.whole_controls_after_equal,"whole actual controls unchanged");
 return{schema:"heptatorch.root.a834."+kind+".complete-typed-stage-review.v1",status:clone?"PASS_COMPLETE132_EXACT_REFERENCE_OBSERVATIONS":"PASS_COMPLETE94_EXACT_OBSERVATIONS_ONE_NATIVE_CLEAR_FAILURE_OPEN",application_job:clone?"1a2d7e2b909-2493-3234":"1a2d7e0182f-2493-31fd",original_report:a.pin,reference:b.pin,terminal:tr.pin,compared_cases:n,passed_cases:passed,compared_complete_stages:complete,planned_stages:clone?132:96,whole_input_files:inputs,all_numbers_preserve_original_JSON_tokens:true,differences:[],case_results:rows,terminal_result:{exit_code:term.exit_code,CPU_seconds:term.actual_child_CPU_seconds,wall_seconds:term.elapsed_seconds,dual_EOF:true,cleanup_complete:true},native_or_reference_rerun:false,full_rewrite_complete:false};
}