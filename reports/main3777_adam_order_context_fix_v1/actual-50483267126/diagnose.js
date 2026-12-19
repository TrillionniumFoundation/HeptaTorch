function diagnoseAdam16ActualContextFailure(input,identity){
"use strict";
let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("Adam16 actual context diagnosis: "+m);};
const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
const parse=new Function(input.strictJSON.raw+"\nreturn parseLargeLosslessJson;")();
need(eq(identity(input.strictJSON.raw),input.strictJSON.identity),"whole original strict parser");
const sources={};for(const [name,row]of Object.entries(input.sources)){
 need(typeof row.raw==="string"&&eq(identity(row.raw),row.identity),"whole fixed source "+name);sources[name]=row.raw;
}
const docs={};for(const [name,row]of Object.entries(input.official)){
 need(eq(identity(row.raw),row.identity),"entire original official response "+name);docs[name]=parse(row.raw).value;
}
const {run,jobs,artifacts}=docs;
need(run.id===50483267126&&run.head_sha==="65591efeca2b6152b5ea84494e270d3608a8f39a"&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure","original terminal failure unchanged");
need(jobs.total_count===1&&jobs.jobs.length===1,"whole actual one-job list");
const job=jobs.jobs[0];need(job.id===155769765721&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="failure","same exact actual job");
need(artifacts.total_count===2&&artifacts.artifacts.length===2&&artifacts.artifacts.every(x=>x.workflow_run.id===run.id&&x.workflow_run.head_sha===run.head_sha),"two complete original artifact metadata objects; no ZIP download");
const reports={};for(const row of input.reports){
 need(eq(identity(row.raw),row.identity),"whole original received report "+row.path);
 need(!Object.hasOwn(reports,row.path),"unique selected original report");
 reports[row.path]=row;
}
need(Object.keys(reports).length===29,"all selected original complete reports");
const reg=parse(reports["run.json"].raw).value,cold=parse(reports["cold/result.json"].raw).value;
const a=parse(reports["cold/a/native/build.json"].raw).value,b=parse(reports["cold/b/native/build.json"].raw).value;
const source={bytes:12195074,sha256:"c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"};
const normal=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"];
const keys=["GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF"];
need(eq(Object.keys(reg.context).sort(),keys.slice().sort())&&reg.context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&reg.context.GITHUB_RUN_ID===String(run.id)&&reg.context.GITHUB_SHA===run.head_sha&&reg.context.GITHUB_RUN_ATTEMPT==="1"&&reg.context.GITHUB_JOB===job.name,"complete actual official context");
need(eq(reg.phases.map(x=>x.phase),normal.concat("custody"))&&reg.phases.every(x=>x.status==="PASS"),"seven original build phases plus later successful custody");
need(eq(cold.source,source)&&cold.application_compiler_linker_children===128&&cold.separately_recorded_fresh_linker_children===8&&cold.units_per_cold===63&&cold.independently_produced_objects===126,"complete cold reported counts and source");
const native={bytes:13737984,sha256:"d57d9c9f0df713813b0026b7d4b7d3e2371fe4410dbbbe0b81059a7d05ada623"};
need(eq(cold.native,native)&&a.native_bytes===native.bytes&&b.native_bytes===native.bytes&&a.native_sha256===native.sha256&&b.native_sha256===native.sha256,"both complete original build reports agree on actual image");
for(const row of reg.phases){
 const p=parse(reports["processes/"+row.phase+"/runner.json"].raw).value;
 need(eq(p,row.process_receipt),"entire original phase receipt "+row.phase);
 for(const stream of ["stdout","stderr"]){
  need(eq(identity(reports["processes/"+row.phase+"/runner."+stream].raw),{bytes:p[stream+"_bytes"],sha256:p[stream+"_sha256"]}),"entire original phase EOF stream "+row.phase+"/"+stream);
 }
 need(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&!["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"].some(k=>p[k]&&(!Array.isArray(p[k])||p[k].length)),"original successful phase terminal "+row.phase);
}
need(sources.run.includes('NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")'),"whole run source exact seven NORMAL phases");
need(sources.run.includes('values = {key: os.environ[key] for key in keys if key in os.environ}')&&sources.run.includes('return values'),"original runtime context reads only available environment keys");
need(sources.supervisor.includes("env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})"),"complete original supervisor explicitly isolates the three variables");
const bm=/before = b'([^']*)'/.exec(sources.resource),am=/after = b'''([\s\S]*?)'''/.exec(sources.resource);
need(bm&&am,"complete original resource insertion literals");
const before=bm[1].replace(/\\n/g,"\n"),after=am[1];
need(sources.supervisor.split(before).length===2&&!sources.supervisor.includes(after),"one original resource insertion site");
const derivedSupervisor=sources.supervisor.replace(before,after);
need(derivedSupervisor.split(after).length===2&&derivedSupervisor.replace(after,before)===sources.supervisor,"whole original resource supervisor inverse");
need(derivedSupervisor.includes("env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})"),"resource observations do not propagate GitHub environment");
const isolatedContext=Object.fromEntries(keys.filter(k=>["PATH","LANG","LC_ALL"].includes(k)).map(k=>[k,null]));
need(eq(isolatedContext,{}),"exact child context from the unchanged original environment is empty");
const expectedConjunct=[
'    need(registry["status"]=="PASS_COMPLETE_MAIN3777_ADAM_ORDER_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"',
'         and registry["source"]==SOURCE and registry["context"]==run.workflow_context()',
'         and registry["failed_phases"]==[] and registry["earlier_failure_conclusions_changed"] is False',
'         and registry["qualification"]=="HOLD" and registry["runtime_qualified"] is False',
'         and registry["application_executed"] is False and registry["Torch_executed"] is False',
'         and tuple(row["phase"] for row in registry["phases"])==run.NORMAL,',
'         "all seven current phases in exact order and build-only outcome")'
].join("\n");
need(sources.binding.includes(expectedConjunct),"entire actual failing combined predicate");
const directOrder=['binding=B.verify(gate,producer,config)','config.update(native=binding["native"],native_binding_pending=False,','result["complete_initial_cold_binding"]=binding','report["actual_native"]=binding["native"]','command(side+"/native16",argv,output/"processes"/side/"native")'];
for(let i=0;i<directOrder.length;i++){
 need(sources.controller.split(directOrder[i]).length===2,"unique direct outer gate point "+i);
 if(i)need(sources.controller.indexOf(directOrder[i-1])<sources.controller.indexOf(directOrder[i]),"outer verifies before observing "+i);
}
need(sources.wrapper.indexOf("for name,want in manifest['files'].items():admit(HERE/name,want)")<sources.wrapper.indexOf("terminal=P.execute("),"original manifest verifies the whole staged config before the child");
need(sources.observer.indexOf("config_raw=admit(HERE/'production-binding.json')")<sources.observer.indexOf("production,production_pin=A.admit(")&&sources.observer.indexOf("production,production_pin=A.admit(")<sources.observer.indexOf("for index,spec in enumerate(plan['cases']):"),"actual inner admission occurs before all original cases");
need(sources.comparator.includes("current_build=admission_module.verify(Path(config['gate_root']),Path(config['producer_root']),config)")&&sources.comparator.includes("current_build==saved_admission"),"pure comparator repeats complete admission with the same pinned config");
const log=input.log.raw;need(eq(identity(log),input.log.identity),"entire original official log");
const lines=log.split("\n"),records=[];
for(const [ordinal,line]of lines.entries()){const m=/^(?:\uFEFF)?(\d{4}-\d\d-\d\dT[^ ]+) (.*)$/.exec(line);if(!m)continue;records.push({line:ordinal+1,timestamp:m[1],text:m[2],raw:line});}
const failures=records.filter(x=>x.text==="ValueError: Adam successor cold admission: all seven current phases in exact order and build-only outcome");
need(failures.length===2,"both original complete inner rejection messages");
const traces=failures.map(end=>{
 const prior=records.filter(r=>r.line<=end.line&&r.line>=end.line-20);
 const start=prior.findLastIndex(r=>r.text==="Traceback (most recent call last):");
 need(start>=0,"complete original inner traceback starts");return prior.slice(start);
});
need(traces.every(t=>t.some(x=>x.text.includes("/source/native/native.py"))&&t.some(x=>x.text.includes("/source/native/build_admission.py"))),"both original traces pass through the staged observer and admission module");
const publicSummaries=records.filter(r=>r.text.startsWith("{")).map(r=>{try{return{...r,value:parse(r.text).value};}catch{return null;}}).filter(Boolean);
const wrappers=publicSummaries.filter(r=>r.value.status==="FAIL_RETAINED"&&r.value.error&&r.value.error.includes("complete unchanged original native observation terminal predicates"));
need(wrappers.length===2&&wrappers.every(r=>["cases","cycles","snapshots","frames"].every(k=>r.value[k]===null)),"original failed-wrapper counts remain null");
const applications=publicSummaries.filter(r=>r.value.status==="INCOMPLETE_OR_FAILED"&&Object.hasOwn(r.value,"actual_native"));
need(applications.length===1&&eq(applications[0].value.actual_native,native)&&applications[0].value.failure===null&&["native_case_processes_actual","cycles_actual","snapshots_actual","frames_actual"].every(k=>applications[0].value[k]===null),"original outer summary after both rejected attempts");
const applicationStep=job.steps.find(x=>x.number===12),custodyStep=job.steps.find(x=>x.number===13);
need(applicationStep.conclusion==="failure"&&custodyStep.conclusion==="success"&&applicationStep.completed_at<=custodyStep.started_at&&job.steps.find(x=>x.number===11).conclusion==="success","actual official application-before-custody order");
function values(registry,context){
 return[
  {expression:'registry["status"] == PASS_COMPLETE_MAIN3777_ADAM_ORDER_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY',actual:registry.status,expected:"PASS_COMPLETE_MAIN3777_ADAM_ORDER_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY",passes:registry.status==="PASS_COMPLETE_MAIN3777_ADAM_ORDER_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"},
  {expression:'registry["source"] == SOURCE',actual:registry.source,expected:source,passes:eq(registry.source,source)},
  {expression:'registry["context"] == run.workflow_context()',actual:registry.context,expected:context,passes:eq(registry.context,context)},
  {expression:'registry["failed_phases"] == []',actual:registry.failed_phases,expected:[],passes:eq(registry.failed_phases,[])},
  {expression:'registry["earlier_failure_conclusions_changed"] is False',actual:registry.earlier_failure_conclusions_changed,expected:false,passes:registry.earlier_failure_conclusions_changed===false},
  {expression:'registry["qualification"] == "HOLD"',actual:registry.qualification,expected:"HOLD",passes:registry.qualification==="HOLD"},
  {expression:'registry["runtime_qualified"] is False',actual:registry.runtime_qualified,expected:false,passes:registry.runtime_qualified===false},
  {expression:'registry["application_executed"] is False',actual:registry.application_executed,expected:false,passes:registry.application_executed===false},
  {expression:'registry["Torch_executed"] is False',actual:registry.Torch_executed,expected:false,passes:registry.Torch_executed===false},
  {expression:'tuple(row["phase"] for row in registry["phases"]) == run.NORMAL',actual:registry.phases.map(x=>x.phase),expected:normal,passes:eq(registry.phases.map(x=>x.phase),normal)}
 ];
}
const appView={...reg,phases:reg.phases.slice(0,7)};
const outer=values(appView,reg.context),inner=values(appView,isolatedContext);
need(outer.every(x=>x.passes)&&inner.filter(x=>!x.passes).length===1&&!inner[2].passes,"source-derived original application boundary has only context mismatch");
need(sources.run.includes('registry["phases"].append(row)')&&sources.run.includes('if set(NORMAL) <= passed else "INCOMPLETE_OR_FAILED"')&&sources.run.includes('registry["earlier_failure_conclusions_changed"] = False')&&sources.run.includes('registry["failed_phases"] = [item["phase"] for item in registry["phases"] if item["status"] == "FAIL"]'),"complete original custody transition preserves the other compound-predicate fields");
need(sources.wideController.includes('outer=G.context()')&&sources.wideController.includes('G.save(output/"outer-context.json",dict(schema="heptatorch.wide3870.application-outer-context.v1",context=outer))')&&sources.wideController.includes('"--upstream",str(upstream),"--context",str(output/"outer-context.json"),"--output",str(binding_out)]'),"3870 explicitly preserves actual outer context before original supervision");
need(sources.wideBinding.includes('ctx_raw,ctx_fact=G.read(a.context);ctx=G.decode(ctx_raw)')&&sources.wideBinding.includes('result=admit(*paths,ctx["context"],config)')&&sources.wideBinding.includes('registry["context"]==current_context')&&sources.wideBinding.includes('[r["phase"] for r in registry["phases"]]==list(R.NORMAL) and len(R.NORMAL)==7'),"3870 keeps full exact context and seven-stage checks through the explicit data argument");
return{schema:"heptatorch.adam16.actual-context-failure.diagnosis.v1",status:"PASS_READ_ONLY_ACTUAL_FAILURE_DIAGNOSIS_ONLY",checks,
 original_run:{id:run.id,job:job.id,head:run.head_sha,attempt:1,conclusion:"failure"},
 original_compound_predicate:expectedConjunct,
 final_received_registry:{identity:reports["run.json"].identity,phase_population:reg.phases.map(x=>x.phase),truth_with_actual_outer_context:values(reg,reg.context),truth_with_original_isolated_child_context:values(reg,isolatedContext)},
 application_boundary:{basis:"source-derived seven-row prefix of the complete final registry, official step order, and actual successful outer B.verify control flow; not a separately received pre-custody run.json",separate_raw_snapshot_received:false,exact_raw_pre_custody_identity:null,outer_context:reg.context,inner_context:isolatedContext,outer_original_predicate_terms:outer,inner_original_predicate_terms:inner,only_failed_term:inner[2].expression,outer_return_proven_by_actual_summary_and_exact_control_flow:true,original_phase_order_is_not_the_defect:true},
 complete_original_inner_tracebacks:traces,complete_original_failed_wrapper_summaries:wrappers,complete_original_application_summary:applications[0],
 original_context_transport:{supervisor:identity(sources.supervisor),resource_wrapper:identity(sources.resource),source_derived_supervisor:identity(derivedSupervisor),environment_keys:["PATH","LANG","LC_ALL"],runtime_context_keys:keys,context_available_in_child:isolatedContext},
 original_complete_native_reports:{a:reports["cold/a/native/build.json"].identity,b:reports["cold/b/native/build.json"].identity,cold:reports["cold/result.json"].identity,native,runtime_build_children:128,fresh_linker_children:8,native_or_ELF_bytes_downloaded_here:false,application_qualification:"HOLD"},
 source_control_flow_inference:{native_case_loop_reached_on_either_side:false,original_success_report_case_counts:null,original_completed_case_count_report_available:false,public_reference_reexecuted:false},
 existing3870:{controller:identity(sources.wideController),build_admission:identity(sources.wideBinding),same_empty_environment_mismatch_present:false,production_modified:false},
 complete_original_official_steps:job.steps,complete_original_artifact_metadata:artifacts.artifacts,
 complete_source_inputs:Object.fromEntries(Object.entries(input.sources).map(([k,v])=>[k,{origin:v.origin,identity:v.identity}])),
 all_original_failures_and_null_counts_preserved:true,code_or_process_execution_performed:false,archive_ZIP_received:false
};
}