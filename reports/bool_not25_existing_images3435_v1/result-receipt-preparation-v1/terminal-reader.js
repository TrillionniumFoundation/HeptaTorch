function createBool25ExistingImagesTerminalReader(inputRaw,U){
 const EXPECT={bytes:234451,sha256:"31b7202142f9e713bfd8dd359fa025edea54ac6f95a43fb43a188385a46c2b2c"};
 function need(ok,msg){if(!ok)throw Error("fixed Bool25 existing-image result: "+msg);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(same(U.identity(inputRaw),EXPECT),"complete fixed source-input bytes");
 const input=JSON.parse(inputRaw),tuple=input.execution,sources=input.complete_sources;
 const parse=new Function(input.complete_lexical_parser+"\nreturn parseBoolReceiptDiagnosticJSON;")();
 need(same(U.identity(input.complete_lexical_parser),input.lexical_parser_pin),"unchanged lexical parser");
 need(same(U.identity(input.complete_workflow),input.workflow_pin),"complete fixed workflow");
 for(const[n,pin]of Object.entries(input.pins))need(typeof sources[n]==="string"&&same(U.identity(sources[n]),pin),"complete source "+n);
 const contract=parse(sources["contract.json"]).value,fixture=parse(sources["fixtures.json"]).value,wf=parse(input.complete_workflow).value;
 need(tuple.run_id===50434553475&&tuple.job_id===155615893807&&tuple.workflow_id===459980578&&tuple.attempt===1&&tuple.head_sha==="18f0367eec1feb33136857abf5932028988214ad","fixed actual receiving tuple");
 need(contract.application_workflow_path===tuple.workflow_path&&contract.dedicated_namespace==="tests/bool_not25_existing_images3435_v1","current application path");
 need(Object.keys(wf.jobs).length===1&&wf.jobs.native.steps.length===12,"complete original twelve steps");
 const stepNames=wf.jobs.native.steps.map(x=>x.name);
 const selectedReports=["application/report.json","application/reference/report.json","application/native/report.json","application/pure/report.json","application/qualification/report.json","application/cold-binding/binding.json"];
 need(fixture.cases.length===1&&fixture.cases[0].plan.public_commands===25&&fixture.cases[0].plan.tensors===5,"original bounded fixture");
 need(sources["archive.py"].includes('archive = output / "evidence.tar.xz"')&&sources["archive.py"].includes('format=tarfile.PAX_FORMAT'),"original complete ordinary archive");
 need(sources["run.py"].includes('actual_qualification=qualification')&&sources["run.py"].includes('existing_original3435_images_reused=True'),"full app result is in archive");
 const admission={schema:"heptatorch.bool25.existing-images.result-reader-source-admission.v1",status:"PASS_FIXED_TERMINAL_AND_ARCHIVE_SOURCE_MAP_ONLY",source_input:EXPECT,execution:tuple,complete_source_pins:input.pins,workflow:input.workflow_pin,complete_selected_report_paths:selectedReports,expected_archive_ZIP_members:["evidence.tar.xz","manifest.json","checksums.json","readback.json"],actual_result_received:false,native_executed_by_reader:false,Torch_executed_by_reader:false,compiler_executed:false,qualification:"HOLD"};
 function read(actual){
  need(actual&&["run_raw","jobs_raw","artifacts_raw","job_log_raw"].every(k=>typeof actual[k]==="string"),"all four complete actual original raw strings");
  const run=parse(actual.run_raw).value,jobs=parse(actual.jobs_raw).value,arts=parse(actual.artifacts_raw).value;
  need(run.id===tuple.run_id&&run.run_attempt===1&&run.head_sha===tuple.head_sha&&run.workflow_id===tuple.workflow_id&&run.event==="push","complete run fixed identity");
  need(run.path===tuple.workflow_path&&run.repository?.full_name===input.repository,"official workflow/repository");
  need(run.status==="completed"&&typeof run.conclusion==="string"&&run.conclusion.length>0,"actual terminal run; queued remains unreceived");
  need(jobs.total_count===jobs.jobs.length&&jobs.jobs.length===1,"entire attempt1 jobs population");
  const job=jobs.jobs[0];need(job.id===tuple.job_id&&job.run_id===tuple.run_id&&job.head_sha===tuple.head_sha&&job.run_attempt===1&&job.status==="completed"&&typeof job.conclusion==="string","exact terminal job");
  need(Array.isArray(job.steps)&&job.steps.every(s=>typeof s.name==="string"&&s.status==="completed"),"complete terminal step metadata");
  const expectedSteps=stepNames.map(name=>{const found=job.steps.filter(s=>s.name===name);need(found.length<=1,"no duplicate expected step "+name);return found.length?{name,observed:true,complete_original:found[0]}:{name,observed:false,actual_state:"MISSING_UNKNOWN"};});
  need(arts.total_count===arts.artifacts.length,"complete official artifact listing");
  need(new Set(arts.artifacts.map(x=>x.id)).size===arts.artifacts.length,"unique official artifact IDs");
  for(const a of arts.artifacts)need(a.workflow_run?.id===tuple.run_id&&a.workflow_run?.head_sha===tuple.head_sha,"original artifact run association");
  const matches=arts.artifacts.filter(a=>a.name===tuple.artifact_name);need(matches.length<=1,"one fixed application archive");
  const artifact=matches[0]??null;if(artifact)need(Number.isSafeInteger(artifact.id)&&artifact.id>0&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest)&&artifact.expired===false,"actual finalized archive identity");
  const records=[];let offset=0;
  for(const line of actual.job_log_raw.split("\n")){
   const text=line.replace(/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z /,"").replace(/\r$/,"");
   if(text.startsWith("{")&&text.endsWith("}")){
    let parsed;try{parsed=parse(text).value;}catch(_){parsed=null;}
    if(parsed&&typeof parsed==="object"&&typeof parsed.schema==="string"&&["heptatorch.bool-not25.application.v1","heptatorch.bool-not25.qualification.v1","heptatorch.bool-not25.reference.v1","heptatorch.bool-not25.native.v1","heptatorch.bool-not25.native-pure.v1","heptatorch.bool25.existing-image-binding.v1","heptatorch.current-f32-small-reduce.whole-native-archive-readback.v1"].includes(parsed.schema))records.push({original_line_offset:offset,complete_original_line:line,complete_JSON_raw:text,identity:U.identity(text),complete_record:parsed});
    if(parsed?.status==="BOOL3435_EXISTING_IMAGES_NOT25_APPLICATION_ARTIFACT_IDENTITY")records.push({original_line_offset:offset,complete_original_line:line,complete_JSON_raw:text,identity:U.identity(text),complete_record:parsed});
   }
   offset+=line.length+1;
  }
  const one=schema=>{const rows=records.filter(x=>x.complete_record.schema===schema);need(rows.length<=1,"unique observed summary "+schema);return rows[0]??null;};
  const application=one("heptatorch.bool-not25.application.v1"),qualification=one("heptatorch.bool-not25.qualification.v1");
  const readback=one("heptatorch.current-f32-small-reduce.whole-native-archive-readback.v1");
  const identityRows=records.filter(x=>x.complete_record.status==="BOOL3435_EXISTING_IMAGES_NOT25_APPLICATION_ARTIFACT_IDENTITY");
  need(identityRows.length<=1,"unique artifact identity log");
  if(identityRows.length){need(artifact!==null,"printed artifact has official finalized match");const p=identityRows[0].complete_record;need(p.NATIVE_ARTIFACT_ID===String(artifact.id)&&p.NATIVE_ARTIFACT_DIGEST===artifact.digest.slice(7)&&typeof p.NATIVE_ARTIFACT_URL==="string"&&p.NATIVE_ARTIFACT_URL.endsWith("/artifacts/"+artifact.id),"official full artifact identity agrees with original log");}
  if(readback){const p=readback.complete_record;need(p.schema==="heptatorch.current-f32-small-reduce.whole-native-archive-readback.v1"&&p.transport_only===true&&p.native_build_success_inferred===false&&p.native_qualification_inferred===false&&p.Torch_qualification_inferred===false,"archive readback remains transport only");}
  const appStep=expectedSteps[8],appState=appStep.observed?appStep.complete_original.conclusion:"MISSING_UNKNOWN";
  let claimed=null;
  if(application){const a=application.complete_record;need(typeof a.status==="string"&&typeof a.qualification==="string"&&(typeof a.native_executed==="boolean"||a.native_executed===null)&&(typeof a.Torch_executed==="boolean"||a.Torch_executed===null),"original application summary fields");claimed={status:a.status,qualification:a.qualification,native_executed:a.native_executed,Torch_executed:a.Torch_executed};}
  if(run.conclusion==="success"){need(job.conclusion==="success"&&expectedSteps.every(s=>s.observed&&s.complete_original.conclusion==="success"),"successful original12 step outcomes");need(application&&qualification&&artifact&&readback&&identityRows.length===1,"all success summaries and finalized archive");need(application.complete_record.status===contract.actual_success_status&&qualification.complete_record.status===contract.actual_success_status,"successful bounded application summaries");}
  return {schema:"heptatorch.bool25.existing-images.terminal-source-map-result.v1",status:"PASS_COMPLETE_OFFICIAL_TERMINAL_AND_LOG_RECEIPT_ONLY",execution:tuple,complete_actual_input_identities:Object.fromEntries(Object.entries(actual).map(([k,v])=>[k,U.identity(v)])),complete_original_run:run,complete_original_jobs:jobs,complete_original_artifacts:arts,complete_expected_step_outcomes:expectedSteps,complete_original_printed_records:records,complete_finalized_application_artifact:artifact,original_archive_ZIP_digest:artifact?artifact.digest:null,original_archive_ZIP_bytes:artifact?artifact.size_in_bytes:null,original_application_step_state:appState,original_application_claim:claimed,actual_application_report_state:"NOT_YET_RECEIVED",actual_qualification_report_state:"NOT_YET_RECEIVED",actual_counts:null,complete_report_selection:selectedReports,complete_all_original_archive_members_required:true,complete_archive_transport_required_before_data_qualification:true,original_report_fields_must_not_be_truncated:true,original14_fields_or_expected_values_modified:false,original_failed_application_reclassified:false,complete_original_job_log_received:true,complete_original_archive_ZIP_received:false,complete_original_report_payloads_received:false,complete_native_images_received:false,source_VM_or_native_or_Torch_reexecuted:false,bounded_application_qualification_verified_by_this_reader:false,qualification:"HOLD"};
 }
 return {source_admission:admission,read};
}
