async function analyzeTypedSource26(I, read, H, decode) {
  const checks=[];
  function need(ok,name){checks.push({name,pass:!!ok});if(!ok)throw new Error(name);}
  const id=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  async function whole(pin){const raw=await read(pin);need(eq(H.identity(raw),id(pin)),"whole "+pin.path);return raw;}
  async function parts(pin){
    const m=JSON.parse(await whole(pin));need(m.schema==="heptatorch.complete-UTF8-parts.v1"&&m.complete===true,"complete parts "+pin.path);
    need(m.part_count===m.parts.length&&m.part_bytes_bound===600000,"part population and bound "+pin.path);
    let raw="",offset=0;for(let j=0;j<m.parts.length;j++){const p=m.parts[j];need(p.ordinal===j&&p.offset_bytes===offset,"part exact order "+pin.path+" "+j);const s=await whole(p.pin);need(p.pin.bytes<=600000,"part bound "+j);raw+=s;offset+=p.pin.bytes;}
    need(offset===m.complete_identity.bytes&&eq(H.identity(raw),id(m.complete_identity)),"whole reassembly "+pin.path);return raw;
  }
  const terminal=await parts(I.terminal_manifest),wrapper=JSON.parse(await parts(I.wrapper_manifest));
  need(!wrapper.isError&&wrapper.structuredContent.content===terminal,"complete original tool wrapper contains complete original terminal");
  const rw=JSON.parse(await whole(I.run_metadata)),jw=JSON.parse(await whole(I.jobs_metadata));
  const run=JSON.parse(rw.structuredContent.content),jobs=JSON.parse(jw.structuredContent.content);
  const job=jobs.jobs.find(x=>x.id===I.job_id);
  need(run.id===I.run_id&&run.head_sha===I.head&&run.path===I.workflow&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="success","exact original successful run");
  need(job&&job.run_id===I.run_id&&job.head_sha===I.head&&job.status==="completed"&&job.conclusion==="success","exact original successful job");
  need(job.steps.every(x=>x.status==="completed"&&x.conclusion==="success"),"all original job steps successful");
  const decoded=decode(terminal,I.transport,H);
  need(decoded.errors.length===0&&decoded.incomplete_streams===0,"complete console records without decoder errors");
  const expected=["complete-input-readback.json","typed26.stdout","typed26.stderr","typed26.exit","typed26/source-report.json","complete-actual-readback.json"];
  need(eq(decoded.groups.map(x=>x.name),expected)&&I.original_files.length===6,"all six original file names and order");
  const raw={},facts=[];for(let n=0;n<expected.length;n++){const name=expected[n],g=decoded.groups[n],p=I.original_files[n];need(p.original_name===name&&g.completed===true&&g.errors.length===0&&g.encoding==="utf-8","complete original stream "+name);raw[name]=await whole(p.pin);need(raw[name]===g.complete_utf8&&eq(H.identity(raw[name]),g.complete_identity),"saved original equals complete decoded bytes "+name);facts.push({name,identity:g.complete_identity,part_count:g.part_count});}
  const pre=JSON.parse(raw[expected[0]]),summary=JSON.parse(raw[expected[1]]),source=JSON.parse(raw[expected[4]]),final=JSON.parse(raw[expected[5]]);
  need(pre.schema==="heptatorch.typed-permute-noad.SOURCE-preflight.v1"&&pre.status==="PASS_COMPLETE_SOURCE_INPUTS","original preflight verdict");
  need(pre.actual_CPython===true&&pre.actual_HIA_compiler===false&&pre.actual_Torch===false&&pre.actual_native===false,"original preflight scope");
  need(pre.inputs.length===12&&new Set(pre.inputs.map(x=>x.path)).size===12&&pre.compiled_python.length===5,"actual complete input and compilation population");
  for(const c of pre.compiled_python)need(pre.inputs.some(x=>x.path===c.path&&eq(id(x),id(c))),"compiled source belongs to original inputs "+c.path);
  need(raw["typed26.exit"]==="0\n"&&raw["typed26.stderr"]==="","exact original exit and empty stderr");
  need(summary.status==="PASS_SOURCE_CONTROLS"&&summary.checks===26&&eq(summary.report,H.identity(raw["typed26/source-report.json"])),"original stdout binds entire source report");
  need(source.schema==="heptatorch.typed-permute-noad.source-controls.v1"&&source.status==="PASS_SOURCE_CONTROLS","original source verdict");
  need(source.positive_controls===8&&source.negative_controls===18&&source.checks.length===26&&new Set(source.checks.map(x=>x.name)).size===26,"actual original 8 positive and 18 refusal population");
  for(const c of source.checks)need(c.status==="PASS","original check "+c.name);
  for(const c of source.checks.slice(8))need(c.observed.expected_refusal===true&&typeof c.observed.exception_type==="string"&&c.observed.exception_type.length>0&&typeof c.observed.complete_message==="string"&&typeof c.observed.complete_traceback==="string"&&c.observed.complete_traceback.length>0,"original refusal preserved "+c.name);
  need(source.CPython_source_compiled===true&&source.original_parser_structure_ssa_executed===true&&source.actual_suite_compiled_only===true&&source.entire_changed_units_reversed===true,"original actual SOURCE execution flags");
  for(const key of ["HIA_compiler_executed","HIA_execution","Torch_executed","actual_suite_executed","full_PyTorch_qualification","global64_callgraph_checked","native_executed","numerical_tensor_math_performed"])need(source[key]===false,"original SOURCE limit "+key);
  need(source.complete_functions_examined===260&&source.complete_function_checks.length===260,"original 260 actual function checks");
  for(const c of source.complete_function_checks)need(c.status==="PASS"&&c.exact_header_entry===true&&c.original_structure===true,"original parser function "+c.role+" "+c.name);
  need(source.new_guard_rows===36&&source.complete_static_guard_domain.length===36&&source.complete_changed_function_inverses.length===2&&source.complete_unchanged_functions.length===128,"original finite source population");
  need(source.actual_plan_source_population.executed===false&&source.actual_plan_source_population.paired===70&&source.actual_plan_source_population.native_only===15,"original actual-suite compile-only boundary");
  need(eq(source.actual_checker_program,id(I.checker))&&pre.inputs.some(x=>eq(id(x),id(I.checker))),"actual checker fixed source binding");
  need(final.schema==="heptatorch.typed-permute-noad.SOURCE26-actual-readback.v1"&&final.status==="PASS26_ACTUAL_CPYTHON_SOURCE_CONTROLS_ONLY","original final readback verdict");
  need(eq(final.complete_original_reports.typed26,source),"entire original source report equals entire embedded final report");
  need(final.complete_original_exit_codes.typed26===0&&final.actual_workflow_step_outcomes.SOURCE_INPUTS_OUTCOME==="success"&&final.actual_workflow_step_outcomes.SOURCE_TYPED_OUTCOME==="success","original final outcomes");
  need(final.complete_validation_failures.length===0&&final.missing_or_unreadable_files.length===0&&final.complete_primary===null,"original final no missing reports or failures");
  need(final.source_controls===26&&final.positive_controls===8&&final.negative_controls===18&&final.actual_CPython===true,"original final actual source population");
  for(const key of ["actual_HIA_compiler","actual_Torch","actual_native","candidate_installation_admitted","full_PyTorch_qualification","numerical_tensor_math_performed","original_reports_modified"])need(final[key]===false,"final actual scope "+key);
  need(final.files.length===5,"five original retained source records");for(let n=0;n<5;n++)need(final.files[n].path===expected[n]&&eq(id(final.files[n]),facts[n].identity),"final file whole identity "+expected[n]);
  return {schema:"heptatorch.typed-permute-noad.actual-source26-independent-readback.v1",status:"PASS_ORIGINAL_ACTUAL_CPYTHON_SOURCE26_READBACK_ONLY",run_id:I.run_id,job_id:I.job_id,head:I.head,workflow:I.workflow,original_run_conclusion:run.conclusion,original_job_conclusion:job.conclusion,terminal_identity:H.identity(terminal),complete_original_files:facts,original_source_status:source.status,original_final_status:final.status,actual_positive_controls:8,actual_refusal_controls:18,actual_total_controls:26,actual_function_structure_checks:260,source_guard_rows:36,actual_CPython:true,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,actual_suite_executed:false,candidate_installation_admitted:false,full_PyTorch_qualification:false,numerical_tensor_math_performed:false,original_verdicts_changed:false,complete_original_check_results:source.checks.map(x=>({name:x.name,status:x.status,expected_refusal:x.observed.expected_refusal??null})),validation_check_count:checks.length,complete_validation_checks:checks};
}
