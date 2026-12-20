function reviewFixed1071Window2Preparation(input,U,gitBlobSha,parseJSON){
"use strict";
const rows=[],need=(v,s)=>{if(!v)throw Error("fixed1071 window2 preparation review: "+s);rows.push(s);};
const equal=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&equal(a[k],b[k]));};
const raw=input.complete_raw,pins=input.complete_pins;
for(const[name,pin]of Object.entries(pins)){
 need(typeof raw[name]==="string","complete original input "+name);
 const id=U.identity(raw[name]);need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&gitBlobSha(raw[name])===pin.blob_sha,"entire byte and Git binding "+name);
}
const json=name=>{const p=parseJSON(raw[name]);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"strict complete JSON "+name);return p.value;};
const run=json("run"),jobs=json("jobs"),artifacts=json("artifacts"),profile=json("profile"),host=json("host_input"),pending=json("pending_output"),projection=json("projection"),readLedger=json("read_ledger"),plan=json("plan"),collection=json("collection"),replayInput=json("replay_input");
need(run.id===50555634386&&run.run_attempt===1&&run.head_sha==="a7453c6b8938297a9565c2a8e888c967635c18e2"&&run.workflow_id===460868530&&run.path===".github/workflows/hia-main3908-original48-streaming-receive.yml"&&run.event==="push","exact original receiver identity");
need(run.status==="queued"&&run.conclusion===null,"preserve returned parent queued snapshot without demanding parent success");
need(jobs.total_count===17&&jobs.jobs.length===17&&new Set(jobs.jobs.map(j=>j.id)).size===17,"entire17-job attempt page");
const selected=jobs.jobs.filter(j=>j.id===155998393565);need(selected.length===1,"one original window2 job");const job=selected[0];
need(job.name==="deliver (2)"&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="success","terminal original window2 success");
const stepNames=["Set up job","Checkout exact complete fixed1071 streaming receiver","Admit all complete source files and exact CPython before any original bytes","Check the same complete fixed source and original selection","Download exactly the prepared artifact ID from this run","Validate all handoff bytes and emit this full bounded original window","Retain complete failure metadata without repeating successful original windows","Always preserve complete delivery and failure evidence","Post Checkout exact complete fixed1071 streaming receiver","Complete job"];
need(equal(job.steps.map(s=>s.name),stepNames),"all ten original selected job steps");
for(let i=0;i<job.steps.length;i++)need(job.steps[i].status==="completed"&&job.steps[i].conclusion===(i===6?"skipped":"success")&&(i===0||job.steps[i].number>job.steps[i-1].number),"complete original step status "+i);
need(artifacts.total_count===6&&artifacts.artifacts.length===6&&new Set(artifacts.artifacts.map(a=>a.id)).size===6,"entire current six-artifact page");
for(const a of artifacts.artifacts)need(a.expired===false&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,"original artifact same run/head "+a.id);
const artifact=artifacts.artifacts.find(a=>a.id===17340729180),handoff=artifacts.artifacts.find(a=>a.id===17337107491);
need(artifact&&artifact.name==="hia-main3908-original48-streaming-window-2-50555634386-1"&&artifact.size_in_bytes===52621&&artifact.digest==="sha256:53dc49e4494c3cfcc615cc92bebd34375cfc0a49faee0296bfe7ded0942f0666","exact original window2 artifact metadata only");
need(handoff&&handoff.name==="hia-main3908-original48-streaming-handoff-50555634386-1"&&handoff.size_in_bytes===65963053&&handoff.digest==="sha256:1dc5839833c3fee702d9cc6373f7bf1c3faa74d0a707fc559cfd34e81c6c7bb7","exact same-run original handoff artifact");
need(U.identity(raw.log).bytes===3459024&&U.identity(raw.log).sha256==="1538e5dad6a9473686631dd49435b950e2945ea93413b22e05aa2431aaac55fd"&&raw.log.length>0,"whole original dedicated job log frozen without stream decode");
need(U.identity(raw.log).bytes<=profile.limits.maximum_log_bytes,"whole original log below unchanged16MiB cap");
need(equal(host.complete_profile,{blob_sha:pins.profile.blob_sha,bytes:pins.profile.bytes,sha256:pins.profile.sha256})&&equal(host.window_input.complete_host_profile,host.complete_profile),"full fixed original profile bound twice");
for(const name of ["run","jobs","artifacts","log"])need(equal(host.window_input.complete_official_pins[name],pins[name]),"exact new official pin supplied to original loader "+name);
need(host.window_input.window===2&&!Object.hasOwn(host.window_input,"execution_start")&&Object.keys(host.window_input.prior_part_receipt_pins).length===0,"pending host input without START or previous parts");
need(profile.limits.raw_part_bytes===675000&&profile.limits.canonical_base64_characters===900000&&profile.limits.complete_chunk_characters===16384&&profile.limits.maximum_stream_bytes===1048576&&profile.limits.maximum_encoded_characters_per_window===4194304&&profile.limits.maximum_window_original_file_references_bytes===67108864&&profile.limits.maximum_window_files_including_metadata===256&&profile.limits.maximum_log_bytes===16777216,"all original bounded profile limits unchanged");
need(profile.limits.whole_file_aggregate_allocated===false&&profile.limits.all_originals_aggregate_allocated===false,"original non-aggregate allocation boundary");
need(Object.keys(profile.complete_sources).length===12&&equal(profile.complete_sources.executor.blob_sha,pins.executor.blob_sha)&&equal(profile.complete_sources.window.blob_sha,pins.window.blob_sha),"all12 fixed production host sources");
need(pins.executor.blob_sha==="692373aa4bd18d7c3156b38dd8482a4374181078"&&pins.loader.blob_sha==="62cd382bc8ecc14f78ff9cefc76409fb210bf909","entire original executor and loader unchanged");
need(pending.operation==="pending-no-window-read"&&pending.complete_result.status==="HOLD_EXPLICIT_ACTUAL_WINDOW_EXECUTION_REQUIRED"&&pending.complete_result.window===2,"pending result remains explicit HOLD");
need(pending.complete_plan_admission.checks===18443&&equal(pending.complete_plan_admission,pending.complete_result.complete_plan_admission),"entire original18443 plan result retained twice exactly");
need(pending.complete_plan_admission.host_original_payload_files_received===0&&pending.complete_plan_admission.native_or_application_qualified===false,"pending source admission is not payload or runtime qualification");
for(const key of ["original_log_reads","original_stream_decodes","original_byte_publications","originalZIP_reads"])need(pending.complete_result[key]===0,"pending original counter "+key);
need(pending.complete_result.actual_START_created===false&&pending.originalZIP_read===false&&pending.native_or_Torch_executed===false&&pending.numerical_semantics_executed===false,"no actual execution boundaries changed");
need(readLedger.complete_reads.length===23&&readLedger.complete_reads.every((r,i)=>r.ordinal===i&&r.status==="PASS_COMPLETE_BYTES"),"stable request-order full23-read audit");
need(readLedger.actual_state_loads===0&&readLedger.actual_state_stores===0&&readLedger.original_log_reads_during_pending===0&&readLedger.original_part_reads===0&&readLedger.original_stream_decodes===0&&readLedger.original_byte_publications===0&&readLedger.actual_START_created===false,"all pending IO counters zero");
for(const r of readLedger.complete_reads)need(replayInput.complete_allowed_source_and_metadata_inputs.some(p=>p.role===r.role&&equal(p.pin,r.pin)),"complete allowed read row "+r.ordinal);
const w=plan.complete_windows[2],cw=collection.complete_windows[2],parts=w.complete_part_ordinals.map(o=>plan.complete_parts[o]),files=w.file_ordinals.map(o=>plan.complete_files[o]);
need(w.window===2&&w.complete_part_ordinals.length===197&&w.complete_part_ordinals.every((x,i)=>x===508+i),"all197 contiguous parts508..704");
need(w.file_ordinals.length===181&&w.file_ordinals.every((x,i)=>x===508+i),"all181 referenced files508..688");
need(w.raw_part_bytes===27597167&&parts.reduce((s,p)=>s+p.raw_identity.bytes,0)===27597167,"exact27597167 source-planned raw bytes");
need(w.complete_file_bytes_referenced===31790861&&files.reduce((s,f)=>s+f.complete_identity.bytes,0)===31790861,"exact31790861 whole-file reference bytes");
need(cw.complete_EOF.complete_encoded_characters===3178380&&cw.complete_EOF.data_encoded_characters===3137372&&cw.complete_EOF.index_encoded_characters===41008&&3137372+41008===3178380,"complete prepared encoded budget including original index");
need(cw.complete_EOF.complete_encoded_characters<=4194304&&w.complete_file_bytes_referenced<=67108864&&w.file_ordinals.length+2<=256,"original prepared limits remain bounded before actual delivery-proof accounting");
need(pending.complete_plan_admission.actual_delivery_proof_encoded===null,"actual delivery proof encoding remains unknown until actual receiver");
need(equal(projection.complete_window_plan,w)&&equal(projection.complete_window_collection,cw),"entire fixed window plan and collection rows");
for(let i=0;i<files.length;i++)need(equal(projection.complete_referenced_files[i],files[i]),"complete lossless referenced row including physical metadata "+files[i].ordinal);
for(const p of parts)need(p.window===2&&p.raw_identity.bytes<=675000&&p.start>=0&&p.end_exclusive-p.start===p.raw_identity.bytes&&p.chunk_count>=1&&p.encoded_characters<=1048576,"full original arbitrary-byte interval metadata "+p.ordinal);
const finishing=files.filter(f=>Math.max(...f.complete_parts.map(p=>p.window))===2).map(f=>f.ordinal);
const prior=[...new Set(finishing.flatMap(o=>plan.complete_files[o].complete_parts.filter(p=>p.window<2).map(p=>p.ordinal)))].sort((a,b)=>a-b);
need(finishing.length===180&&finishing.every((x,i)=>x===508+i)&&equal(finishing,pending.complete_result.expected_finishing_file_ordinals)&&equal(finishing,projection.complete_finishing_file_ordinals),"exact180 finishing files508..687");
need(prior.length===0&&equal(prior,pending.complete_result.required_prior_part_ordinals)&&equal(prior,projection.complete_required_prior_part_ordinals),"no prior part needed inW2");
const f=plan.complete_files[688];
need(f.path==="admission/wide-source/prepared/source/source-admission.json"&&f.complete_identity.bytes===4868694&&f.complete_identity.sha256==="83b3fd011742a70bd3e4082878a433bcebac4fd9eb3833d76b65e17e13f1a8e8","entire deferred file688 original identity");
need(f.complete_parts.length===8&&f.complete_parts.every((p,i)=>p.ordinal===704+i&&p.window===(i===0?2:3)),"file688 exact eight intervals704..711 spanningW2/W3");
need(f.complete_parts[0].raw_identity.bytes===675000&&f.complete_parts[0].raw_identity.sha256==="1bd233245085c88f7793cb391b04bbfd3a25e3cd1eb18508defa23015c3b1e9f","part704 exact persisted-byte requirement for next window");
need(equal(projection.complete_deferred_file_ordinals,[688])&&!finishing.includes(688),"file688 explicitly deferred, never181 whole completions");
const priority=files.filter(f=>f.case_priority);
need(priority.length===164&&priority.every((f,i)=>f.ordinal===508+i)&&plan.complete_files.filter(f=>f.case_priority).at(-1).ordinal===671,"last164 priority case files belong to this source window");
const w3=plan.complete_windows[3],finish3=w3.file_ordinals.filter(o=>Math.max(...plan.complete_files[o].complete_parts.map(p=>p.window))===3);
const prior3=[...new Set(finish3.flatMap(o=>plan.complete_files[o].complete_parts.filter(p=>p.window<3).map(p=>p.ordinal)))].sort((a,b)=>a-b);
need(finish3.includes(688)&&prior3.includes(704),"original executor will require saved part704 forW3 whole-file688");
need(raw.executor.includes('const pw=d.plan.complete_windows[n],finishing=pw.file_ordinals.filter(o=>Math.max(...d.plan.complete_files[o].complete_parts.map(p=>p.window))===n);')&&raw.executor.includes('for(const ordinal of finishing){')&&raw.executor.includes('await Window.finalizeFile(token,ordinal,rows,{read:publication.read,publish:publication.publish})'),"unchanged actual executor derives and finalizes only last-window whole files");
need(raw.executor.indexOf('if(!options||options.execute_actual_window_bytes!==true)')<raw.executor.indexOf('durable complete START is required')&&raw.executor.indexOf('durable complete START is required')<raw.executor.indexOf('store(guardPrefix+n,{status:"STARTED"'),"original pending return precedes START requirement and actual state mutation");
need(raw.executor.includes('store("R1071:PART:"+receipt.ordinal,{complete_index:pin});')&&raw.executor.includes('complete exact previous part index without reinflating'),"unchanged durable part index and prior-window continuation path");
need(raw.window.includes('if(receipts.length!==f.complete_parts.length)throw Error("every original file part required before whole completion");')&&raw.window.includes('if(offset!==f.complete_identity.bytes||!eq(actual,f.complete_identity))throw Error("complete original file SHA and EOF");'),"whole-file finalizer retains all parts SHA and EOF requirement");
need(raw.loader.includes('execute_actual_window_bytes===true')&&raw.loader.includes('pending host must not read actual window or raw bytes')&&raw.loader.includes('pending host must not publish actual bytes'),"unchanged loader pending capabilities prohibit payload IO");
return{
 schema:"heptatorch.main3908.fixed1071.window2-official-and-cross-window-source-review.v1",
 status:"PASS_COMPLETE_OFFICIAL_AND_SOURCE_PENDING_ONLY",
 check_count:rows.length,complete_checks:rows,complete_input_pins:pins,
 original_run:{id:run.id,head_sha:run.head_sha,run_attempt:run.run_attempt,status:run.status,conclusion:run.conclusion},
 complete_original_selected_job:job,complete_original_window2_artifact:artifact,complete_original_handoff_artifact:handoff,
 window2:{parts:197,part_range:[508,704],referenced_files:181,whole_file_reference_bytes:31790861,finishing_files:180,finishing_range:[508,687],raw_bytes:27597167,prepared_encoded_characters:3178380,actual_delivery_encoded_including_proof:null,required_prior_parts:[],priority_case_files:164},
 complete_deferred_file688:f,window3_expected_prior_part_ordinals:prior3,
 complete_pending_output:pending.complete_result.complete_input_identity,
 original_payload_bytes_decoded:0,original_payload_files_received:0,actual_START_created:false,refs_written:false,
 original_full_collection_and_application_qualified:false,
 note:"Only official terminal job metadata, original source, and prepared plan were checked. All encoded payload, actual delivery proof, durable part publication, whole-file SHA reconstruction and numeric qualification remain for a separately authorized actual execution."
};
}
