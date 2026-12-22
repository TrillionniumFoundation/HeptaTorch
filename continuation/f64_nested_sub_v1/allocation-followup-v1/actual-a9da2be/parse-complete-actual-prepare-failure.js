function createAllocationPrepareFailureEvidence(H) {
 async function run(I,readWhole) {
  const checks=[];function need(v,label){if(!v)throw Error(label);checks.push({label,passed:true});}
  async function read(p){const raw=await readWhole(p);need(typeof raw==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(raw)[k]===p[k]),"complete input "+p.path);return raw;}
  const terminal=await read(I.terminal),tool=JSON.parse(await read(I.tool_return));
  need(tool.isError!==true&&tool.structuredContent.content===terminal,"complete original tool return and exact terminal");
  const R=JSON.parse(await read(I.run)),J=JSON.parse(await read(I.jobs)),A=JSON.parse(await read(I.artifacts)),job=J.jobs.find(j=>j.id===I.job_id);
  need(R.id===I.run_id&&R.head_sha===I.head_sha&&R.path===I.workflow_path&&R.status==="completed"&&R.conclusion==="failure","actual completed failed run");
  need(job&&job.run_id===R.id&&job.head_sha===I.head_sha&&job.status==="completed"&&job.conclusion==="failure","actual same-head completed failed job");
  need(JSON.stringify(job.steps.filter(s=>s.conclusion==="failure").map(s=>s.number))==="[9]","only candidate prepare step9 failed");
  for(const n of [4,5,6,7,8,19,20])need(job.steps.find(s=>s.number===n)?.conclusion==="success","actual prior or retention step "+n+" passed");
  need(job.steps.filter(s=>s.number>=10&&s.number<=18).every(s=>s.conclusion==="skipped"),"compiler and both allocation trials never executed");
  const P=Function(await read(I.general_parser)+";return createView44TerminalEvidenceParser")()(H),parsed=P.parseTerminal(terminal);
  const whole={schema:"heptatorch.actual.complete-terminal-JSON-and-marker-parse.v1",line_count:parsed.line_count,complete_JSON_objects:parsed.objects,complete_plain_pass:parsed.plain_pass,complete_markers:parsed.markers};
  need(JSON.stringify(whole,null,2)+"\n"===await read(I.complete_parse),"complete actual JSON parse equality");
  const controls=parsed.objects.filter(o=>o.value?.status==="PASS_ALLOCATION_CLASSIFICATION_AND_RAW_TRANSPORT_SOURCE_ONLY");
  need(controls.length===1&&controls[0].exact_timestamp_stripped_JSON===await read(I.actual_SOURCE_report),"complete actually printed SOURCE control report");
  const C=controls[0].value;
  need(C.actual_CPython===true&&C.actual_native===false&&C.actual_HIA===false&&C.actual_Torch===false&&C.synthetic_response_classification_only===true,"actual source execution and unexecuted native scopes");
  need(C.classification_cases===31&&C.positive_cases===3&&C.rejection_cases===28&&C.cases.length===31&&C.cases.every(x=>x.status==="PASS"&&x.synthetic_only===true&&x.actual_classification===x.expected_classification),"all31 actual finite classification controls");
  need(C.real_file_IO_and_full_transport===true&&C.actual_transport.full_large_bytes===76800&&C.actual_transport.large_parts===3&&C.actual_transport.reconstructed_files.length===2,"actual complete real-file transport control");
  need(JSON.stringify(C.complete_inputs)===JSON.stringify(C.complete_inputs_after)&&C.error===null,"whole input readback and no hidden SOURCE failure");
  const raw=terminal.split(/\r?\n/),actual=[];let group=0;
  for(let i=0;i<raw.length;i++){const text=raw[i].replace(/^\d{4}-\d\d-\d\dT\S+\s/,"");if(text.startsWith("##[group]")){group++;continue;}if(text==="##[endgroup]"){group=Math.max(0,group-1);continue;}if(!group)actual.push({line:i+1,text,original:raw[i]});}
  const start=actual.findIndex(x=>x.text==="Traceback (most recent call last):"),end=actual.findIndex((x,i)=>i>=start&&x.text==="ValueError: original activation changes only its exact three fields");
  need(start>=0&&end>start,"complete actual same prepare exception");
  const trace=actual.slice(start,end+1);
  need(trace.some(x=>x.text.includes("prepare.py"))&&trace.some(x=>x.text.includes("line 61, in main")),"actual failed source location");
  need(!actual.some(x=>/^(ALLOCATION_QUALIFICATION_RAW|PASS_BOTH_COLD_NESTED_ALLOCATION|PASS_NESTED_ALLOCATION_ROLLBACK)/.test(x.text)),"no absent native allocation result inferred");
  return {schema:"heptatorch.actual.nested-allocation-prepare-failure.v1",status:"ACTUAL_SOURCE31_PASSED_PREPARE_STEP9_FAILED_NATIVE_UNEXECUTED",run_id:R.id,job_id:job.id,head_sha:R.head_sha,workflow_path:R.path,terminal_identity:H.identity(terminal),check_count:checks.length,checks,complete_steps:job.steps,complete_actual_traceback:trace,complete_actual31_SOURCE_control_report:C,complete_actual31_stdout_object:controls[0],complete_parse:I.complete_parse,actual_completed_layers:{source_classification_controls:31,source_positive_controls:3,source_rejection_controls:28,real_file_IO_transport:true,original_SOURCE_activation:true,original_SOURCE_admission_before_compiler:true,candidate_SOURCE_graph:false,candidate_compiler:false,candidate_cold_ELF:false,native_low_RLIMIT_trials:false,native_allocation_rollback:false},source_correction_already_published:{commit:"b258faa70e2ba4435fa594e2dace1671edd24ee5",complete_sub_and_allocation_five_file_inverse:I.complete_correction,qualification_transferred:false},complete_artifact_metadata:A,artifact_archive_downloaded:false,old_image_qualification_transferred:false,allocation_qualified:false};
 }
 return {run};
}
