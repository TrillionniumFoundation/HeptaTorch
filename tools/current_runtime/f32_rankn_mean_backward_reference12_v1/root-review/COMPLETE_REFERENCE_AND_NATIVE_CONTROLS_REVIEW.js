function(){
 const C=eval(load("source:codec:raw")),canon=eval("("+load("r70:canonical-JSON-function")+")"),replay=eval("("+load("r71:replay-full-inverse-function")+")");
 const need=(v,m)=>{if(!v)throw Error(m);},typed=s=>JSON.parse(s,(k,v,c)=>typeof v==="number"?{__json_number__:c.source}:v),same=(a,b)=>canon(a)===canon(b),pin=(raw)=>C.pin(C.bytes(raw)),get=p=>{const x=load("r74:mean-backward12-ref:"+p);need(x&&typeof x.raw==="string","original present "+p);return x;};
 const invraw=load("r74:mean-backward12-control-inverse").raw,inv=JSON.parse(invraw),worker=load("r74:mean-backward12-worker").raw,outer=load("r74:mean-backward12-outer").raw;
 need(same(pin(inv.complete_original_worker),inv.original_worker)&&same(pin(worker),inv.new_worker)&&worker===inv.complete_new_worker,"full original/new worker identities");
 need(same(pin(inv.complete_original_outer),inv.original_reference_outer)&&same(pin(outer),inv.new_outer)&&outer===inv.complete_new_outer,"full original/new outer identities");
 need(inv.complete_original_worker.includes(inv.complete_original_admission_main)&&worker.includes(inv.complete_new_admission_main),"whole before/after admission main contained");
 need(replay(inv.complete_original_admission_main,inv.admission_main_edits,inv.complete_new_admission_main)===13,"all thirteen main replacements reverse exactly");
 need(replay(inv.complete_original_outer,inv.outer_edits,outer)===1,"one outer role replacement reverse exactly");
 const referenceWorker=get("reference-controls-v1/CHECK_MEAN_BACKWARD_REFERENCE12.py");
 need(referenceWorker.raw.includes(inv.complete_shared_scenario)&&worker.includes(inv.complete_shared_scenario)&&same(pin(inv.complete_shared_scenario),inv.original_reference_scenario),"whole shared graph and run-case byte identity");
 need(referenceWorker.raw.split(inv.complete_shared_scenario).length===2&&worker.split(inv.complete_shared_scenario).length===2,"exactly one shared scenario");
 const before=inv.complete_original_worker,functions=["load","content_pair","_check_fallback_client_sources","_audit_exact_rankn_fallback"];
 const body=(s,n)=>{const start=s.indexOf("def "+n+"(");need(start>=0,"function start "+n);const end=s.indexOf("\ndef ",start+1);return s.slice(start,end<0?s.length:end).trimEnd()+"\n";};
 const originalHelpers=functions.map(n=>{const a=body(before,n),b=body(worker,n);need(a===b,"complete original helper "+n);return{name:n,content:pin(a)};});
 const reportFile=get("actual-reference12-v1/ACTUAL_REFERENCE_REPORT.json"),r=JSON.parse(reportFile.raw),rt=typed(reportFile.raw);
 const terminalFile=get("actual-reference12-v1/process/TERMINAL.json"),t=JSON.parse(terminalFile.raw),requestFile=get("actual-reference12-v1/process/REQUEST.json"),q=JSON.parse(requestFile.raw);
 const planFile=get("reference-controls-v1/PLAN12_MEAN_BACKWARD.json"),plan=JSON.parse(planFile.raw),pt=typed(planFile.raw);
 const expectedLimits={CPU_seconds:90,alarm_seconds:120,outer_seconds:150,AS_bytes:2147483648,nice:19,aggregate_cgroup_enforced:false};
 need(r.status==="PASS_COMPLETE_FIXED_TORCH_MEAN_BACKWARD_COHORT"&&r.completed_cases===12&&r.passed_cases===12&&r.completed_stages===96&&r.differences===0&&r.Torch_executed===true&&r.native_HIA_executed===false&&r.source_VM_executed===false&&r.high_rank_backward_executed===true,"actual original fixed-reference result");
 need(same(q.limits,expectedLimits)&&same(r.limits,expectedLimits)&&r.observed_original_resource_bounds===true,"original reference resource limits");
 need(t.status==="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"&&t.exit_code===0&&t.protocol_pass===true&&t.retry_count===0&&!t.timed_out&&t.stderr_EOF&&t.stdout_EOF&&t.cleanup_complete&&t.all_owned_process_identities_gone&&t.actual_child_CPU_seconds<90&&t.elapsed_seconds<150&&t.final_readback_within_original_outer_bound,"original complete reference supervisor");
 need(same(rt.input_bindings_before,rt.input_bindings_after)&&rt.input_bindings_before.length===8,"all original8 typed inputs unchanged");
 need(same(r.site_before,r.site_after)&&r.site_before.files===15400&&r.site_before.bytes===794430212&&r.site_before.whole_population===true&&r.reference.git==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&r.reference.version==="2.15.0+cpu","actual full fixed Torch site");
 need(get("actual-reference12-v1/result/REPORT.json").raw===reportFile.raw&&get("reference-controls-v1/REQUEST.json").raw===requestFile.raw,"complete original duplicate report/request agreement");
 need(same(q.worker.content,referenceWorker.pin)&&same(q.plan.content,planFile.pin)&&same(t.worker_report,reportFile.pin)&&same(t.request,requestFile.pin),"whole actual reference control/report joins");
 for(const name of ["stdout.original.log","stderr.original.log"])need(same(t[name],get("actual-reference12-v1/process/"+name).pin),"whole original terminal stream "+name);
 need(plan.cases.length===12&&r.cases.length===12,"whole fixed case population");
 const labels=["initial","mean_forward","backward_seed","backward_accumulated","zero_grad_false","backward_after_zero","zero_grad_none","backward_after_none"],cases=[];
 for(let i=0;i<12;i++){const c=r.cases[i],s=plan.cases[i],f=get("actual-reference12-v1/result/case-"+String(i).padStart(2,"0")+".RESULT.json");need(same(typed(f.raw),rt.cases[i])&&same(rt.cases[i].spec,pt.cases[i]),"whole typed original case "+i);
 need(c.case===i&&s.case===i&&c.status==="PASS_COMPLETE_REFERENCE_CASE"&&c.finish_ok===true&&!c.native_process_started&&same(c.stages.map(x=>x.label),labels),"all eight complete observations "+i);
 need(s.operation==="mean_omitted"&&s.requires_grad===true&&s.dtype===0&&s.shape.length>=5&&s.shape.length<=64&&same(s.backward_retain_graph,[true,true,true,false]),"exact declared domain "+i);
 need(c.stages[0].graph===null,"initial graph absent "+i);
 for(const st of c.stages.slice(1)){const g=st.graph;need(g.type==="MeanBackward0"&&g.name==="MeanBackward0"&&g.leaf_variable_is_parameter===true&&same(g.saved_self_sym_sizes,s.shape)&&g.saved_self_sym_numel===s.logical_count,"all actual retained/released saved mean metadata "+i);}
 cases.push({case:i,rank:s.shape.length,construction:s.construction,numel:s.logical_count,seed:s.seed,original:f.pin,stages:8});}
 const decoded=load("r74:mean-backward12-ref-decoded");
 return{schema:"heptatorch.root.mean-backward12-reference-and-controls-review.v1",status:"PASS_ALL25_ORIGINALS_12_CASES_96_STAGES_AND_COMPLETE_CONTROL_INVERSES",reference_report:reportFile.pin,reference_terminal:terminalFile.pin,reference_request:requestFile.pin,all25_originals:decoded,whole_fixed_site:r.site_before,whole8_typed_physical_inputs_unchanged:true,actual_reference:t,all12_cases:cases,controls:{worker:pin(worker),outer:pin(outer),inverse:pin(invraw),original_helpers:originalHelpers,main_exact_forward_and_reverse:13,outer_exact_forward_and_reverse:1,whole_shared_scenario:pin(inv.complete_shared_scenario),original13_41_status7_adjacent147_then_typed96_preserved:true,declared_wire_contract:"One actual63328/v4, four57 retained graph states, eight53, one8, one or two92, optional93 and owned saved96/mode7/action7; no optimizer updates."},native_application_executed:false,whole_target_qualification:false};
}
