function reviewActualInt643439NativeInlineFailure(input,identity){
 const checks=[];function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
 const run=JSON.parse(input.run),jobs=JSON.parse(input.jobs),artifacts=JSON.parse(input.artifacts),contract=JSON.parse(input.contract),wf=JSON.parse(input.workflow);
 need(run.id===50430604148&&run.run_attempt===1&&run.head_sha==="7b105ca0e37a90bafe07d4a4aff632b30b747455"&&run.status==="completed"&&run.conclusion==="failure","complete original failed terminal run");
 need(run.path===".github/workflows/hia-retained-bool-ordinary57-int64-affinity3439-native.yml"&&run.repository.full_name==="TrillionniumFoundation/HeptaTorch","exact original repository and workflow");
 need(jobs.total_count===1&&jobs.jobs.length===1,"whole job metadata page");const job=jobs.jobs[0];
 need(job.id===155602844386&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="failure","exact original job failure");
 const core=["Set up job",...wf.jobs.native.steps.map(s=>s.name)],by=new Map(job.steps.map(s=>[s.number,s]));
 need(core.length===14&&job.steps.length===18&&by.size===18,"all14 core and4 final step records");
 for(let n=1;n<=14;n++)need(by.get(n)?.name===core[n-1]&&by.get(n)?.status==="completed"&&by.get(n)?.conclusion===(n===12?"failure":"success"),"original exact core step "+n);
 for(const n of [26,27,28,29])need(by.get(n)?.status==="completed"&&by.get(n)?.conclusion==="success","original completed final step "+n);
 need(contract.candidate.bytes===11299969&&contract.candidate.sha256==="9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"&&contract.functions===3439&&contract.units===62&&contract.expected_application_compiler_linker_children===126,"whole original target and native contract");
 for(const [name,raw]of [["archive.py",input.archive],["common.py",input.common]])need(JSON.stringify(identity(raw))===JSON.stringify(contract.local_inputs[name]),"whole original source pin "+name);
 need(artifacts.total_count===1&&artifacts.artifacts.length===1,"whole single artifact page");const artifact=artifacts.artifacts[0];
 need(artifact.id===17290490473&&artifact.size_in_bytes===165782401&&artifact.digest==="sha256:6e21f63eb3ad697429720ff7c587396609ad0f879aecc3800181bc9a736b9ed9"&&artifact.expired===false&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"actual entire original artifact association and official ZIP identity");
 const lines=input.log.split("\n"),traceAt=lines.findIndex(x=>x.includes("Traceback (most recent call last):"));
 need(traceAt>=0,"whole actual traceback exists");
 const trace=[];for(let i=traceAt;i<lines.length;i++){trace.push(lines[i]);if(lines[i].includes("ValueError: bounded whole native proof payload"))break;}
 need(trace.length===10&&trace.some(s=>s.includes("retained_bool_ordinary57_int64_affinity_native3439_v1/archive.py"))&&trace.some(s=>s.includes("line 72, in emit"))&&trace.some(s=>s.includes('need(len(raw) <= 1048576, "bounded whole native proof payload")'))&&trace.at(-1).includes("ValueError: bounded whole native proof payload"),"actual full traceback identifies the original1MiB inline member gate");
 const gateText='need(len(raw) <= 1048576, "bounded whole native proof payload")';
 need(input.archive.includes(gateText)&&input.archive.includes('need(total <= 4194304, "complete native proof inline budget")'),"both complete original inline caps retained");
 const save=input.archive.indexOf('save(output / "complete-archive.json", result)'),emit=input.archive.indexOf("    emit(root)",save);
 need(save>0&&emit>save&&input.archive.includes('with tarfile.open(bundle, "x:gz", compresslevel=1) as archive:'),"whole original writer saves the full archive metadata before its failed inline emitter");
 need(input.archive.includes('need(names and "run.json" in names, "complete attempted run evidence exists")')&&input.archive.includes('names = ["run.json", "admission/result.json", "cold/result.json", "custody/result.json"]'),"whole original emitter starts with required run.json");
 const rows=[];for(let i=0;i<lines.length;i++){const raw=lines[i].replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /,"");if(raw.startsWith("{"))rows.push({line:i+1,value:JSON.parse(raw)});}
 need(rows.length===82,"all whole JSON log objects parsed");
 const chunks=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"),members=[...new Set(chunks.map(r=>r.value.original_member))];
 need(chunks.length===52&&members.length===21&&members.every(s=>s.startsWith("legacy3434-source/")),"only inherited original3434 source streams were emitted");
 const native=rows.filter(r=>r.value.status==="PASS_NATIVE_BUILD_ONLY");
 need(native.length===2&&native.every(r=>r.value.source_sha256===contract.candidate.sha256&&r.value.native_sha256==="7dfac146bd342581f0de233fb302a7919078a2a5c3a52c6f757acda983b71dca"),"two exact actual native build summaries retained without replacing inner reports");
 need(rows.filter(r=>r.value.status==="PASS_EXACT_RETAINED_BOOL_ORDINARY57_INT64_3439_AFFINITY_DOUBLE_COLD_BUILD_ONLY").length===1,"one actual cold summary in full log");
 return {schema:"heptatorch.retained-int643439.actual-inline-export-failure.v1",status:"ACTUAL_NATIVE_STEP10_SUCCESS_ARCHIVE_INLINE_FAILURE_INNER_REPORTS_PENDING",
  checks:checks.length,complete_checks:checks,run:run.id,job:job.id,attempt:1,head:run.head_sha,
  original_run_conclusion:"failure",original_job_conclusion:"failure",complete_original_steps:job.steps,complete_artifact:artifact,
  complete_input_identities:Object.fromEntries(Object.entries(input).map(([k,v])=>[k,identity(v)])),
  complete_actual_traceback:trace,whole_log_json_objects:rows.length,complete_binary_chunk_count:chunks.length,complete_emitted_members:members,
  complete_actual_native_summaries:native,complete_source:contract.candidate,
  source_derived_first_blocked_member:"run.json",first_member_inference_basis:"Required first member; full original emitter order; no new native-prefix chunk in complete log; exact original1MiB exception. No original run.json bytes/size have been received.",
  original_writer_saved_archive_before_inline_export:true,actual_original_ZIP_bytes_received:false,actual_original_run_json_bytes_received:false,
  actual_original_cold_report_bytes_received:false,inner_cold_receipts_verified:false,
  original_native_execution_repeated:false,Torch_executed_this_receipt:false,original_failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"};
}