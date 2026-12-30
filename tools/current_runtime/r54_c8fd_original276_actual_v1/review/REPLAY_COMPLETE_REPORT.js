function reviewSGD(){
 const P=eval("("+load("parseLosslessJSON")+")"),B=eval("("+load("byteTools")+")")(),E=eval("("+load("root:equalJSONValues")+")"),p="root:r54_sgd:actual:",q=P(load(p+"qualification_REPORT.json")),r=P(load(p+"REPORT.json"));
 const need=(v,m)=>{if(!v)throw Error(m)};let frames=0,count=0;const groups=[];
 need(q.status==="PASS_FINITE_COMPARISON"&&r.status==="PASS_FINITE_SGD_COMPARISON"&&q.groups.length===6&&q.candidate_passed===112&&q.regression_passed===52&&q.native_processes===276&&q.native_frame_pairs===12892,"whole finite outcome");
 for(let i=0;i<6;i++){const g=q.groups[i],label=i<2?"baseline":i<4?"candidate":"regression",role=i%2?"canonical-client14":"client14",total=i<4?56:26;
 need(g.label===label&&g.role===role&&g.total===total&&g.complete_capture===true&&g.passed===(i<2?4:total),"whole ordered original group");
 need(g.status===(i<2?"FAIL":"PASS")&&g.process.exit_code===(i<2?1:0)&&g.process.timeout_seconds===600&&!g.process.timed_out&&g.process.stdout_EOF&&g.process.stderr_EOF,"complete unchanged original group");
 const ts=i<4?g.transports:g.native_processes;need(Array.isArray(ts)&&ts.length===total,"every native record");let f=0;
 for(const t of ts){need(t.all_frame_envelopes_and_statuses_checked&&t.clean_eof&&t.process_stopped&&t.exit_code===0&&!t.automatic_request_retry&&t.error===null&&t.cleanup_errors.length===0&&t.attempted_frames===t.completed_frames&&t.stderr.bytes===0&&t.stdout_after_responses.bytes===0,"complete native record");
 need(E(t.binary_before,q.native_images[i<2?"baseline":"candidate"])&&E(t.binary_after,t.binary_before),"whole actual native endpoint");f+=t.completed_frames;count++;}
 need(f===g.native_frame_pairs,"full frame count");if(i>=4)need(g.cases_reported===26&&g.failures.length===0&&g.capture_frames+g.replay_frames===f,"all lifecycle cases");frames+=f;groups.push({label,role,total,passed:g.passed,frames:f});
 }
 need(count===276&&frames===12892&&Object.keys(q.inputs).length===489&&q.all_inputs_unchanged&&r.all_original_inputs_unchanged&&q.changed_inputs.length===0&&r.changed_inputs.length===0,"all populations and unchanged inputs");
 need(r.original_qualifier_supervisor_seconds===900&&r.per_group_seconds===600&&r.per_native_session_seconds===120&&r.original_timeout_cleanup_seconds===10,"original resources");
 need(q.full_optimizer_contract_qualified===false&&q.full_pytorch_rewrite_complete===false&&r.full3043_qualified===false,"finite scope");
 return{schema:"r54.sgd276.root.complete-report-review.v2",status:"PASS_COMPLETE_ORIGINAL276_REPORT_REPLAY_ONLY",job_id:"1a2c46af2e4-49c7-1b89e",report:B.pin(load(p+"REPORT.json")),qualification_report:B.pin(load(p+"qualification_REPORT.json")),groups,complete_native_records:count,frame_pairs:frames,qualified_inputs:489,all_inputs_unchanged:true,resources:{qualifier_seconds:900,group_seconds:600,session_seconds:120,cleanup_seconds:10},qualifier_elapsed_seconds:r.qualification_process.elapsed_seconds,full_optimizer_contract_qualified:false,full_project_status:"HOLD",raw_capture_archive_git_pending:true,individual_case_semantic_replay_pending:true};
}