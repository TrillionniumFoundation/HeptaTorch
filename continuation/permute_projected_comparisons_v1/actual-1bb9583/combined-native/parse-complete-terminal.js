function parseOriginal1bbCombinedTerminal(I,B,H) {
 const checks=[];
 function need(v,label){if(!v)throw Error(label);checks.push({label,passed:true});}
 function ident(raw,pin,label){const got=H.identity(raw);need(["bytes","sha256","blob_sha"].every(k=>pin[k]===undefined||pin[k]===got[k]),label);return got;}
 function whole(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","whole body "+pin.path);ident(raw,pin,"whole pin "+pin.path);return raw;}
 function joined(pin){const m=JSON.parse(whole(pin));need(m.schema==="heptatorch.actual-complete-UTF8-parts.v1"&&m.truncated===false,"complete physical parts manifest");let offset=0,raw="";m.parts.forEach((p,n)=>{need(p.ordinal===n&&p.offset_bytes===offset,"part order/offset "+n);const text=whole(p.pin);raw+=text;offset+=p.pin.bytes;});need(m.part_count===m.parts.length&&offset===m.logical_identity.bytes,"all parts and bytes");ident(raw,m.logical_identity,"whole ordered reassembly");return raw;}
 need(I.schema==="heptatorch.actual.1bb-combined-terminal-input.v1","fixed input");
 const terminal=joined(I.terminal_manifest),tool=JSON.parse(joined(I.original_tool_manifest));
 need(tool.isError===false && tool.structuredContent.content===terminal,"exact single original hosted tool return binds complete terminal");
 const M=JSON.parse(whole(I.metadata)),A=JSON.parse(whole(I.artifacts)),run=M.run,jobs=M.jobs.jobs;
 need(run.id===I.run_id && run.head_sha===I.head_sha && run.path===I.workflow_path && run.status==="completed"&&run.conclusion==="failure"&&run.run_attempt===1,"actual run identity/head/final failure");
 const J=jobs.find(x=>x.id===I.job_id);
 need(jobs.length===1&&J&&J.run_id===I.run_id&&J.head_sha===I.head_sha&&J.status==="completed"&&J.conclusion==="failure","actual unique terminal job");
 const steps=J.steps,failed=steps.filter(x=>x.conclusion==="failure").map(x=>x.number);
 need(JSON.stringify(failed)===JSON.stringify([47,54,55,56,66]),"five exact actual failed steps");
 need([17,46,52,53,57,58,59,60,62,63,64,65,67,68].every(n=>steps.find(x=>x.number===n)?.conclusion==="success"),"actual native/install/independent checks and custody steps passed");
 need([48,49,50,51].every(n=>steps.find(x=>x.number===n)?.conclusion==="skipped"),"dependent numerical populations remained skipped");
 const lines=terminal.split("\n"),actual=lines.map((line,index)=>{const m=/^(\d{4}-\d\d-\d\dT[\d:.]+Z) (.*)$/.exec(line);return m?{line_number:index+1,timestamp:m[1],text:m[2],raw_line:line}:null;}).filter(x=>x&&!x.text.includes("\u001b"));
 function records(prefix){return actual.filter(x=>x.text.startsWith(prefix)).map(x=>({...x,value:JSON.parse(x.text.slice(prefix.length))}));}
 const publicRows=records("PUBLIC4005_DIAGNOSTIC "),nativeRows=records("MSE4005_DIAGNOSTIC ");
 const capture=records("HEPTATORCH_PERMUTE_COMPARISON_CAPTURE_ERROR_V1 "),gate=records("COMPLETE_FIXED27_ACTUAL_OBSERVATION ");
 need(capture.length===1&&gate.length===1,"one actual comparison capture error and original gate result");
 need(capture[0].value.type_name==="FileNotFoundError"&&capture[0].value.original_report_status==="SEMANTIC_DIFFERENCE_OBSERVED"&&capture[0].value.original_gate_changed===false,"capture path error retained original semantic difference");
 need(capture[0].value.message.includes("/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_permute_native_v1/retain_projected_comparisons.py"),"exact failed old-workspace path");
 need(gate[0].value.status==="FAIL"&&gate[0].value.report.bytes===773372413&&gate[0].value.report.sha256==="0d175235501ddb3f42f4f4e0b14a076ff95b2de91406320ab389d15ccaf76699","entire original permute report identity and failed gate");
 need(!actual.some(x=>x.text.startsWith("HEPTATORCH_PERMUTE_COMPARISONS_V1 ")),"no complete54 fields falsely claimed as captured");
 const exports=[];
 function add(name,raw,role,source){const pin={path:I.output_prefix+name,...H.identity(raw)};exports.push({role,pin,source,raw});return pin;}
 const outputSummary=[];
 for(const r of publicRows.filter(x=>x.value.event==="BEGIN_COMPLETE_SELECTED_FIELDS")){
   const b=r.value,end=publicRows.filter(x=>x.value.event==="END_COMPLETE_SELECTED_FIELDS"&&x.value.role===b.role);
   const cs=publicRows.filter(x=>x.value.event==="SELECTED_FIELDS_CHUNK"&&x.value.role===b.role);
   need(end.length===1&&cs.every((x,n)=>x.value.index===n)&&end[0].value.chunks===cs.length,"complete public projection chunk sequence "+b.role);
   const raw=cs.map(x=>x.value.text).join("");ident(raw,b.complete_projection,"entire actual public projection "+b.role);ident(raw,end[0].value.complete_projection,"final actual public projection "+b.role);
   const val=JSON.parse(raw),pin=add("public-"+b.role+"-complete-selected-fields.json",raw,"complete actually transported selected fields, not the entire source report",b);
   outputSummary.push({kind:"public-selected-fields",role:b.role,pin,complete_original_report:b.complete_original_report,value:val});
 }
 for(const r of nativeRows.filter(x=>x.value.event==="BEGIN_COMPLETE_UTF8")){
   const b=r.value,ends=nativeRows.filter(x=>x.value.event==="END_COMPLETE_UTF8"&&x.value.path===b.path);
   const cs=nativeRows.filter(x=>x.value.event==="UTF8_TEXT_CHUNK"&&x.value.path===b.path);
   need(ends.length===1&&cs.every((x,n)=>x.value.index===n)&&ends[0].value.chunks===cs.length,"complete native text sequence "+b.path);
   const raw=cs.map(x=>x.value.text).join("");ident(raw,b,"entire actual native text "+b.path);ident(raw,ends[0].value,"final actual native text "+b.path);
   const pin=add("native-"+b.role.split(":").slice(1).join("-")+".txt",raw,"complete original native process text",b);
   outputSummary.push({kind:"native-complete-text",role:b.role,pin,value:b.path.endsWith(".json")?JSON.parse(raw):null});
 }
 need(outputSummary.filter(x=>x.kind==="public-selected-fields").length===1&&outputSummary.filter(x=>x.kind==="native-complete-text").length===3,"exactly four fully transported source objects");
 const capturePin=add("complete-permute-capture-error.json",JSON.stringify(capture[0].value,null,2)+"\n","complete actual capture error",capture[0]);
 const gatePin=add("complete-permute-workflow-gate-result.json",JSON.stringify(gate[0].value,null,2)+"\n","complete printed actual workflow gate result",gate[0]);
 const optimizerLines=actual.filter(x=>Date.parse(x.timestamp)>=Date.parse(steps.find(x=>x.number===47).started_at)&&Date.parse(x.timestamp)<=Date.parse(steps.find(x=>x.number===47).completed_at));
 need(optimizerLines.filter(x=>x.text==="PASS_COMPLETE_UNIFIED_OPTIMIZER_NATIVE").length===2&&optimizerLines.filter(x=>x.text==="PASS_COMPLETE_UNIFIED_OPTIMIZER_FIXED_REFERENCE").length===1,"both actual native optimizer workers and original Torch worker returned their full completion marker");
 need(optimizerLines.some(x=>x.text==="ValueError: Unified training source: complete exact native and original Torch comparison optimizer/typed-load-f32-moments-to-f64"),"actual named exact optimizer comparison refusal");
 const permuteStep=steps.find(x=>x.number===66),permuteLines=actual.filter(x=>Date.parse(x.timestamp)>=Date.parse(permuteStep.started_at)&&Date.parse(x.timestamp)<=Date.parse(permuteStep.completed_at));
 need(permuteLines.filter(x=>x.text==="COMPLETE_DIAGNOSTIC_OBSERVATION_NATIVE").length===2&&permuteLines.filter(x=>x.text==="COMPLETE_DIAGNOSTIC_OBSERVATION_REFERENCE").length===1&&permuteLines.some(x=>x.text==="SEMANTIC_DIFFERENCE_OBSERVED"),"all three actual permute processes completed before original semantic-difference verdict");
 for(const n of [54,55,56]){const step=steps.find(x=>x.number===n);need(actual.some(x=>Date.parse(x.timestamp)>=Date.parse(step.started_at)&&Date.parse(x.timestamp)<=Date.parse(step.completed_at)&&x.text==="ValueError: Unified training source: complete process identity and only explicit environment updates"),"exact actual private-reference refusal step "+n);}
 const failureExcerpts=failed.map(n=>{const s=steps.find(x=>x.number===n);return {step:s,complete_non_ANSI_output:actual.filter(x=>Date.parse(x.timestamp)>=Date.parse(s.started_at)&&Date.parse(x.timestamp)<=Date.parse(s.completed_at))};});
 const ar=A.structuredContent.artifacts,permute=ar.find(x=>x.id===17581397689);
 need(ar.length===4&&permute&&permute.workflow_run.id===I.run_id&&permute.workflow_run.head_sha===I.head_sha&&!permute.expired,"actual finalized unexpired original permute ZIP identity");
 need(permute.size_in_bytes===16826851287&&permute.digest==="sha256:7ae5a6740cc817526a4f4acf69351f55020829d87cc723b9aa85bb49d401fb84","whole original ZIP expected byte/SHA identity");
 return {schema:"heptatorch.actual.1bb-combined-terminal-result.v1",input:I,checks,check_count:checks.length,terminal_identity:H.identity(terminal),capture_count:1,
 run_identity:{id:run.id,head_sha:run.head_sha,path:run.path,run_attempt:run.run_attempt,conclusion:run.conclusion},complete_job:J,complete_artifact_metadata:ar,
 complete_public_transport_records:publicRows,complete_native_transport_records:nativeRows,complete_actual_failure_outputs:failureExcerpts,
 decoded_original_objects:outputSummary,complete_exports:exports,
 findings:{optimizer:{workers_completed:true,exact_comparison_passed:false,first_reported_case:"optimizer/typed-load-f32-moments-to-f64",actual_field_difference_known:false,prior_a455_timeout_not_reused:true},
 sub12_sub18_mse20:{actual_private_reference_begin_rejected:true,underlying_exact_new_environment_difference_not_in_terminal:true},
 saved_and_view:{independent_steps_52_53_passed:true,not_full_training_qualification:true},
 permute:{actual_process_completion_markers:3,original_status:"SEMANTIC_DIFFERENCE_OBSERVED",exact_54_difference_fields_captured:false,full_original_report:gate[0].value.report,complete_capture_error:capture[0].value,capture_error_pin:capturePin,workflow_result_pin:gatePin},
 qualifications:{full_PyTorch_qualified:false,new_typed_candidate_qualified_by_this_run:false,original_failed_computation_reclassified:false,artifact_transport_only:true}},
 original_terminal_untruncated:true};
}
