async function reviewOriginal35ReceiptsFirstFailure(input,readBlobRaw){
"use strict";
const checks=[],origins=[],raws={};
function need(v,label,detail){checks.push({label,pass:!!v,detail:detail===undefined?null:detail});if(!v)throw Error("Original35 saved first-failure review: "+label);}
const identityRaw=await readBlobRaw(input.sources.identity),utf8Raw=await readBlobRaw(input.sources.utf8),gitRaw=await readBlobRaw(input.sources.git),jsonRaw=await readBlobRaw(input.sources.json),captureRaw=await readBlobRaw(input.sources.capture);
const U=new Function(identityRaw)(),T=new Function(utf8Raw+";return createStrictUtf8();")(),G=new Function("return ("+gitRaw+");")()(T),P=new Function(jsonRaw)(),C=new Function(captureRaw+";return createDptrMetadataCaptureCodec;")()(U,P);
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function verify(raw,pin,label){const id=U.identity(raw);need(typeof raw==="string"&&id.bytes===pin.bytes&&id.sha256===pin.sha256&&G.gitBlob(T.encode(raw))===pin.blob_sha,"complete whole identity "+label);origins.push({label,pin});return raw;}
for(const[name,raw]of Object.entries({identity:identityRaw,utf8:utf8Raw,git:gitRaw,json:jsonRaw,capture:captureRaw}))verify(raw,input.sources[name],name);
for(const[name,pin]of Object.entries(input.files))raws[name]=verify(await readBlobRaw(pin),pin,name);
const run=P(raws.run).value,jobs=P(raws.jobs).value,job=jobs.jobs[0],guard=P(raws.guard).value,issued=P(raws.issued).value,actualInput=P(raws.actual_input).value;
need(run.id===50603748454&&run.workflow_id===461051578&&run.run_attempt===1&&run.head_sha==="7da930798817a655f956df803cf78e1d8d2bcb34"&&run.status==="completed"&&run.conclusion==="failure","exact original failed run");
need(jobs.total_count===1&&jobs.jobs.length===1&&job.id===156144303036&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="failure","sole complete original job tuple");
const failures=job.steps.filter(row=>row.conclusion==="failure"),skipped=job.steps.filter(row=>row.number>=9&&row.number<=16);
need(failures.length===2&&failures[0].number===8&&failures[0].name==="Complete original35 phase: receipts"&&failures[1].number===17,"first receipts failure precedes finalize failure");
need(skipped.length===8&&skipped.every(row=>row.conclusion==="skipped"),"all eight subsequent computation phases skipped");
need(job.steps.find(row=>row.number===18).conclusion==="success"&&job.steps.find(row=>row.number===19).conclusion==="success","archive and upload metadata success does not erase failures");
need(guard.schema==="heptatorch.original35.first-failure-log.one-use-reservation.v1"&&guard.original_log_calls_before_reservation===0&&guard.logical_attempt_reserved===1&&guard.treat_unknown_dispatch_as_consumed===true&&guard.network_dispatch_observed_at_reservation===false&&guard.actual_log_return===null,"honest durable pre-dispatch consumed reservation");
need(guard.complete_run.blob_sha===input.files.run.blob_sha&&guard.complete_jobs.blob_sha===input.files.jobs.blob_sha&&guard.complete_entry.blob_sha===input.files.entry.blob_sha,"guard whole metadata and source join");
need(actualInput.complete_reservation.blob_sha===input.files.guard.blob_sha&&actualInput.no_prior_log_call_by_this_agent===true&&actualInput.complete_entry.blob_sha===input.files.entry.blob_sha,"complete fixed invocation input");
need(issued.logical_API_invocations===1&&issued.request.job_id===156144303036&&issued.request.repo_full_name==="TrillionniumFoundation/HeptaTorch"&&issued.complete_guard.blob_sha===input.files.guard.blob_sha&&issued.retry_prohibited===true,"one exact logged API invocation");
const captured=C.parse(raws.capture);
need(captured.tool_returned===true&&captured.tool_threw===false&&captured.complete_original_tool_throw===null&&captured.original_log_not_yet_interpreted===true&&captured.repeated_API_call===false,"complete reversible uninterpreted original tool return");
need(captured.complete_original_tool_return.isError===false&&captured.complete_original_tool_return.structuredContent.content===raws.log,"captured original tool log is byte-exact saved log");
need(captured.archive_or_payload_decoded===false&&captured.native_or_Torch_executed===false,"collection did not perform any application execution");
const lines=raws.log.split(/\r?\n/),first=lines.findIndex(line=>line.includes("Traceback (most recent call last):"));
need(lines.length===3636&&first===3507,"whole original line population and first traceback coordinate");
need(lines[0].startsWith("\uFEFF2026-12-20T11:06:47.")&&lines.some(line=>line.includes("Cleaning up orphan processes")),"original initial BOM and complete terminal text preserved");
const exact=[
[3509,'main3908_original35_execution_v1/run.py", line 478, in main'],
[3512,'main3908_original35_execution_v1/run.py", line 156, in receipts'],
[3515,'main3908_original35_execution_v1/source_receipts.py", line 439, in admit_Generator64'],
[3518,'main3908_generator131_v1/common.py", line 282, in actual_source_gate'],
[3519,'need(set(composition["complete_sources"]) == {"owners", "probe", "joint"},'],
[3522,'ValueError: main3908 Generator131: complete original report embeds all three raw HIA sources'],
[3536,'ValueError: original35 execution: not every mandatory original phase passed']];
for(const[line,text]of exact)need(lines[line-1].includes(text),"complete saved traceback line "+line,text);
const commonLines=raws.common.split("\n"),receiptLines=raws.source_receipts.split("\n"),runLines=raws.run_source.split("\n");
need(commonLines[281].trim()==='need(set(composition["complete_sources"]) == {"owners", "probe", "joint"},',"actual source line282 matches traceback");
need(receiptLines[438].trim()==="result = common.actual_source_gate(repository, active, inputs)","actual source_receipts line439 direct consumer");
need(runLines[155].includes('R.admit_Generator64('),"actual controller receipts line156");
const contract=P(raws.contract).value,composition=P(raws.composition).value,sourceResult=P(raws.source_result).value,sourceCheck=P(raws.source_check).value;
need(contract.native_execution_enabled===true&&contract.actual_source_qualification.source_run_id===50569940649&&contract.actual_source_qualification.source_job_id===156039285540&&contract.actual_source_qualification.source_publication==="f47a10a14a56d94739ee0e7d3570b08c2a1d01bf","exact active Generator source qualification points to original source run");
const declared=contract.actual_source_qualification.complete_original_files["composition.json"];
need(declared.parts.length===1&&declared.parts[0].blob_sha===input.files.composition.blob_sha&&equal(declared.identity,U.identity(raws.composition))&&equal(sourceResult.complete_reports["composition.json"],U.identity(raws.composition)),"complete original composition joined to active contract and original source result");
need(composition.schema==="heptatorch.main3908.generator-probe64.composition.v1"&&composition.source_only===true&&composition.native_qualification==="HOLD","actual producer composition schema and source-only boundary");
const actualNames=Object.keys(composition.complete_sources).sort(),oldNames=["joint","owners","probe"];
need(equal(actualNames,["frozen_probe","joint","owners","probe"])&&!equal(actualNames,oldNames),"exact actual four-role report falsifies old exact-three guard",actualNames);
const producerAppend='ledger["complete_sources"]["frozen_probe"] = {\n        "identity": C.identity(frozen), "complete_text": frozen.decode("ascii")}';
need(raws.producer.includes(producerAppend)&&raws.producer.includes('ledger["original_four_probe_name_edits"] = rename_edits')&&raws.producer.indexOf(producerAppend)<raws.producer.indexOf('C.write(output / "composition.json", ledger)'),"fixed producer explicitly appends frozen probe before writing whole composition");
need(raws.composer.includes('source_values = {"owners": owner_raw, "probe": probe_raw, "joint": joint}'),"composer intermediate has three roles; final producer has four");
const sources={};
for(const role of actualNames){const row=composition.complete_sources[role];need(equal(Object.keys(row).sort(),["complete_text","identity"])&&typeof row.complete_text==="string"&&/^[\x00-\x7f]*$/.test(row.complete_text),"complete ASCII embedded row "+role);need(equal(U.identity(row.complete_text),row.identity),"whole embedded original identity "+role);sources[role]=row.complete_text;}
need(equal(U.identity(sources.owners),contract.Owner_source)&&equal(U.identity(sources.probe),contract.original_probe),"original owners and probe remain pinned unchanged");
const frozen=contract.original_generator.frozen_probe;
need(equal(U.identity(sources.frozen_probe),{bytes:frozen.bytes,sha256:frozen.sha256}),"fourth frozen probe has its original manifest pin");
need(equal(U.identity(sources.joint),sourceResult.joint_source)&&equal(sourceResult.joint_source,sourceCheck.joint_source),"complete joint identity remains source-result bound");
const occurrences=[];const re=/(?<![A-Za-z_0-9])putw(?![A-Za-z_0-9])/g;let m;while((m=re.exec(sources.frozen_probe)))occurrences.push(m.index);
need(occurrences.length===4&&sources.frozen_probe.split("putw").length===5&&!sources.frozen_probe.includes("cg_putw"),"exact four original frozen probe name sites");
const edits=occurrences.map((offset,index)=>({after:"cg_putw",after_end:offset+index*3+7,after_start:offset+index*3,before:"putw",before_end:offset+4,before_start:offset}));
need(equal(edits,composition.original_four_probe_name_edits),"all four original coordinate edits equal complete producer ledger");
need(sources.frozen_probe.split("putw").join("cg_putw")===sources.probe&&sources.probe.split("cg_putw").join("putw")===sources.frozen_probe,"whole original frozen-to-probe exact forward and reverse");
need(sourceResult.actual_source_call_prediction.external_calls===32739&&sourceResult.actual_source_call_prediction.strict_limit===32768&&sourceResult.actual_source_call_prediction.all_calls===43591,"source predictions are preserved and do not assert native execution");
need(sourceResult.scope.native_qualified===false&&sourceResult.scope.actual_image===null&&sourceResult.scope.original_generator131_qualified===false,"original source evidence remains source-only");
return {schema:"heptatorch.original35.first-receipts-failure.saved-evidence-review.v1",status:"PASS_COMPLETE_SAVED_FAILURE_EVIDENCE_ONLY",original_run:run.id,original_job:job.id,head:run.head_sha,workflow:run.workflow_id,attempt:1,original_actual_status:"FAIL",complete_original_run:input.files.run,complete_original_jobs:input.files.jobs,complete_original_log:input.files.log,complete_uninterpreted_tool_capture:input.files.capture,complete_entry:input.files.entry,complete_reservation:input.files.guard,complete_issued:input.files.issued,complete_input:input.files.actual_input,logical_log_API_invocations:1,complete_original_failed_steps:failures,complete_original_skipped_computation_steps:skipped,complete_first_traceback:lines.slice(3507,3525),complete_finalize_traceback:lines.slice(3530,3539),confirmed_reader_contract_mismatch:{consumer_path:input.files.common.path,line:282,consumer_exact_roles:oldNames,producer_path:input.files.producer.path,producer_schema:composition.schema,producer_final_exact_roles:actualNames,composition:input.files.composition,frozen_probe:U.identity(sources.frozen_probe),owners:U.identity(sources.owners),probe:U.identity(sources.probe),joint:U.identity(sources.joint),complete_four_rename_edits:composition.original_four_probe_name_edits,all_original_sources_and_inverses_verified:true},complete_sources:origins,complete_checks:checks,check_count:checks.length,scope:{official_failure_preserved:true,original_log_API_called_by_reviewer:false,original_log_reread:false,archive_decoded:false,native_executed:false,Torch_executed:false,original35_numerical_executed:false,source_fix_applied:false,refs_written:false,whole_project_status:"HOLD"}};
}