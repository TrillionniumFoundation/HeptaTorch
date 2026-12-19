function createAdam16OriginalReceiptHost(U,UTF8,codec,parseJSON,streamSHA,createChunks,createZip,createTar,createWire,producerFiles){
"use strict";
const need=(v,m)=>{if(!v)throw Error("fixed Adam16 complete host receipt: "+m);};
const pin=raw=>U.identity(raw),json=raw=>{const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,"complete lossless JSON");return p.value;};
const normalize=v=>Array.isArray(v)?v.map(normalize):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,normalize(v[k])])):v;
const same=(a,b)=>JSON.stringify(normalize(a))===JSON.stringify(normalize(b));
const canonical=v=>JSON.stringify(normalize(v),null,2)+"\n";
const frozenCopy=value=>{const copy=JSON.parse(JSON.stringify(value));function freeze(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))freeze(x);Object.freeze(v);}return v;}return freeze(copy);};
const C=createChunks(U.identity,codec,parseJSON,streamSHA),Z=createZip(codec,UTF8,U),T=createTar(codec,UTF8,U,parseJSON),W=createWire(U,UTF8,parseJSON);
const NS="tools/main3777_adam16_actual50498695624_zip_relay_v1/",WF=".github/workflows/hia-main3777-adam16-actual50498695624-zip-relay.yml";
const c=json(producerFiles[NS+"source-contract.json"]),lock=json(producerFiles[NS+"source-lock.json"]),workflow=json(producerFiles[WF]);
need(c.schema==="heptatorch.adam16.actual50498695624.fixed-original-ZIP-relay.v1","fixed exact producer contract");
need(Object.keys(producerFiles).length===23&&Object.keys(lock.files).length===21,"all full producer files required");
for(const [name,wanted]of Object.entries(lock.files))need(same(pin(producerFiles[NS+name]),wanted),"every full fixed producer file "+name);
need(same(c.files,Object.fromEntries(Object.entries(lock.files).filter(([n])=>n!=="source-contract.json"))),"complete contract and source lock agree");
const wfPins=workflow.jobs.relay.steps[1].run.match(/pins=([\s\S]*?)\nfields=/);need(wfPins,"complete workflow dictionary");
for(const [path,wanted]of Object.entries(JSON.parse(wfPins[1])))need(same(pin(producerFiles[path]),wanted),"whole workflow pin "+path);
function originalMetadata(r,j,a,one){
need(r.id===c.run_id&&r.head_sha===c.run_head&&r.repository.full_name===c.repository&&r.head_repository.full_name===c.repository&&r.repository.id===c.repository_id&&r.head_repository.id===c.repository_id&&r.workflow_id===c.workflow_id&&r.run_attempt===1&&r.event==="push"&&r.head_branch===c.branch&&r.path===c.original_workflow&&r.status==="completed"&&r.conclusion==="failure","exact original failed run");
need(j.total_count===1&&j.jobs.length===1,"one original complete job");const job=j.jobs[0];
need(job.id===c.job_id&&job.run_id===r.id&&job.head_sha===c.run_head&&job.run_attempt===1&&job.name==="native"&&job.head_branch===c.branch&&job.status==="completed"&&job.conclusion==="failure"&&same(job.steps,c.complete_original_steps),"all original failed job fields and complete steps");
need(a.total_count===2&&a.artifacts.length===2&&same(a.artifacts,c.complete_original_artifacts)&&same(a.artifacts.filter(v=>v.id===c.artifact_id),[c.complete_fixed_artifact]),"both original artifacts and exact selected application");
need(same(one,c.complete_fixed_artifact),"whole direct original artifact equals full fixed list record");
}
function official(capture,expected){
need(expected.run===50506952078&&expected.head==="11022f140029f4e77aac5a23a0658cd97f17f0dd"&&expected.attempt===1&&Number.isSafeInteger(expected.job)&&expected.job>0&&Number.isSafeInteger(expected.workflow)&&expected.workflow>0,"exact subsequently frozen actual relay tuple is required");
for(const name of ["runRaw","jobsRaw","artifactsRaw","logRaw"])need(typeof capture[name]==="string","whole official receiving "+name);
const run=json(capture.runRaw),jobs=json(capture.jobsRaw),artifacts=json(capture.artifactsRaw);
need(run.id===expected.run&&run.head_sha===expected.head&&run.run_attempt===expected.attempt&&run.workflow_id===expected.workflow&&run.path===WF&&run.event==="push"&&run.head_branch===c.branch&&run.repository.full_name===c.repository&&run.repository.id===c.repository_id&&run.head_repository.full_name===c.repository&&run.head_repository.id===c.repository_id&&run.status==="completed"&&run.conclusion==="success","exact complete successful readonly receiving run");
need(jobs.total_count===1&&jobs.jobs.length===1,"whole one-job receiving page");const job=jobs.jobs[0];
need(job.id===expected.job&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===expected.head&&job.name==="relay"&&job.head_branch===c.branch&&job.status==="completed"&&job.conclusion==="success","exact complete successful readonly receiving job");
const names=["Set up job",...workflow.jobs.relay.steps.map(v=>v.name),"Post "+workflow.jobs.relay.steps[0].name,"Complete job"];
need(same(job.steps.map(v=>v.name),names)&&job.steps.every(v=>v.status==="completed"&&v.conclusion==="success"&&v.started_at&&v.completed_at),"all required actual readonly step records");
need(artifacts.total_count===1&&artifacts.artifacts.length===1,"complete one receiving artifact page");const artifact=artifacts.artifacts[0];
need(artifact.name==="main3777-adam16-original-zip-"+expected.run+"-1"&&Number.isSafeInteger(artifact.id)&&artifact.id>0&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest)&&artifact.expired===false&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha&&artifact.workflow_run.repository_id===c.repository_id&&artifact.workflow_run.head_repository_id===c.repository_id&&artifact.workflow_run.head_branch===c.branch,"complete finalized receiving artifact association");
return {receiving_run:run,receiving_job:job,receiving_artifact:artifact,complete_raw_inputs:{run:pin(capture.runRaw),jobs:pin(capture.jobsRaw),artifacts:pin(capture.artifactsRaw),log:pin(capture.logRaw)},receiving_artifact_ZIP_downloaded:false};
}
async function receive(capture,expected,saveZipPart,onCase){
need(typeof saveZipPart==="function"&&typeof onCase==="function","independent durable whole-part and complete-case receipt callbacks required");
const officialProof=official(capture,expected),rows=C.records(capture.logRaw);
function one(status){const out=rows.filter(r=>r.value.status===status);need(out.length===1,"exact single actual status "+status);return out[0];}
const begin=one("BEGIN_FIXED_ORIGINAL_ADAM16_ZIP_RELAY"),end=one("END_FIXED_ORIGINAL_ADAM16_ZIP_RELAY"),terminal=one("PASS_COMPLETE_ORIGINAL_FAILED_ADAM16_ZIP_ONLY");
const ledger=end.value.complete_population;
need(ledger.schema==="heptatorch.adam16.actual50498695624.stdout-complete-population.v1"&&ledger.status==="PASS_COMPLETE_ORIGINAL_FAILED_ADAM16_ZIP_ONLY"&&ledger.stream_count===14&&Array.isArray(ledger.complete_streams)&&ledger.complete_streams.length===14&&same(ledger.complete_original_ZIP,c.zip)&&same(ledger.complete_original_gzip,c.gzip)&&same(ledger.all_limits,c.limits)&&ledger.original_application_status==="INCOMPLETE_OR_FAILED"&&ledger.original_failure_reclassified===false&&ledger.numeric_failure_cause===null&&ledger.native_or_Torch_reexecuted===false&&ledger.application_qualification==="HOLD","complete original-failure transport census");
need(ledger.producing_run===c.run_id&&ledger.producing_job===c.job_id&&ledger.producing_head===c.run_head&&ledger.producing_attempt===1&&ledger.artifact_id===c.artifact_id,"all fixed original producing identities");
const ledgerPin=pin(canonical(ledger));need(same(ledgerPin,begin.value.complete_ledger)&&same(ledgerPin,end.value.complete_ledger)&&same(ledgerPin,terminal.value.complete_stdout_ledger),"entire original emitted ledger identity");
need(begin.line<end.line&&end.line<terminal.line&&begin.value.stream_count===14&&terminal.value.archive_received===true&&terminal.value.original_complete_file_count===310&&same(terminal.value.complete_original_ZIP,c.zip)&&terminal.value.original_failure_reclassified===false&&terminal.value.numeric_failure_cause===null&&terminal.value.native_executed===false&&terminal.value.Torch_executed===false,"complete BEGIN/chunks/END/terminal ordering and no failure transfer");
const wanted=[["zip/part-000.bin","complete-original-ZIP-part"],["zip/part-001.bin","complete-original-ZIP-part"],["zip/part-002.bin","complete-original-ZIP-part"],["zip-plan.json","complete-original-ZIP-plan"],["receipt-summary.json","complete-receipt-summary"],["source-admission.json","complete-source-admission"]];
for(const stage of ["official-before","official-after"])for(const name of ["run","jobs","artifacts","artifact"])wanted.push([stage+"/"+name+".json","complete-official-metadata"]);
need(same(ledger.complete_streams.map(v=>[v.original_member,v.role]),wanted),"all fourteen exact ordered streams");
const allowed=new Set(wanted.map(v=>v[0])),binary=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"||Object.hasOwn(r.value,"encoded")||Object.hasOwn(r.value,"original_member"));
need(binary.every(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&allowed.has(r.value.original_member)&&r.line>begin.line&&r.line<end.line),"no malformed, hidden or extra binary record filtered away");
let encoded=0;for(const row of binary)encoded+=row.value.encoded.length;
need(encoded===ledger.total_encoded_characters&&encoded<=4194304&&binary.length===ledger.chunk_count,"entire original encoded budget and chunk census");
const streams=new Map(),streamProofs=[];
for(const info of ledger.complete_streams){
const decoded=C.decodeChunks(rows,info.original_member,info.role,info.complete_identity,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:1048576});
need(decoded.chunks.length===info.chunk_count&&same(decoded.proof.compressed_identity,info.compressed_identity)&&decoded.chunks.reduce((n,r)=>n+r.value.encoded.length,0)===info.encoded_characters,"full declared stream compressed identity and intervals");
streams.set(info.original_member,decoded.bytes);streamProofs.push(decoded.proof);
}
const text=name=>{need(streams.has(name),"one complete declared stream");return UTF8.decode(streams.get(name));};
const plan=json(text("zip-plan.json")),receipt=json(text("receipt-summary.json")),source=json(text("source-admission.json"));
need(plan.schema==="heptatorch.adam16.actual50498695624.complete-ZIP-parts.v1"&&plan.status==="PASS_COMPLETE_ORIGINAL_ZIP_PARTS_ONLY"&&plan.producing_run===c.run_id&&plan.producing_job===c.job_id&&plan.producing_head===c.run_head&&plan.producing_attempt===1&&plan.artifact_id===c.artifact_id&&same(plan.complete_original_ZIP,c.zip)&&same(plan.complete_original_gzip,c.gzip)&&plan.original_complete_file_count===310&&plan.complete_original_ZIP_received===true&&plan.every_original_ZIP_member_and_TAR_file_verified===true&&plan.original_failure_reclassified===false&&plan.native_or_Torch_reexecuted===false&&plan.original_application_status==="INCOMPLETE_OR_FAILED"&&plan.original_application_qualification==="HOLD","entire fixed original ZIP plan");
need(receipt.schema==="heptatorch.adam16.actual50498695624.complete-ZIP-receipt.v1"&&receipt.status==="PASS_COMPLETE_ORIGINAL_FAILED_ADAM16_ZIP_ONLY"&&same(receipt.complete_original_ZIP,c.zip)&&same(receipt.complete_original_gzip,c.gzip)&&receipt.complete_original_file_count===310&&receipt.complete_original_ZIP_received===true&&receipt.every_original_TAR_payload_verified===true&&receipt.whole_original_report_fields_preserved_in_ZIP===true&&receipt.no_archived_code_executed===true&&receipt.native_or_Torch_reexecuted===false&&receipt.original_failure_reclassified===false&&receipt.actual_case_results_decoded===false&&receipt.numeric_failure_cause===null&&receipt.original_application_status==="INCOMPLETE_OR_FAILED"&&receipt.original_application_qualification==="HOLD"&&receipt.qualification==="TRANSPORT_ONLY","complete actual transport summary retains original failure");
need(same(pin(text("receipt-summary.json")),ledger.complete_receipt),"full original receipt summary identity");
need(source.schema==="heptatorch.adam16.actual50498695624.relay-source-admission.v1"&&source.status==="PASS_COMPLETE_FIXED_RELAY_SOURCES_ONLY"&&source.all_fixed_source_bytes_compiled===true&&source.original_snapshot_metadata_preserved===true&&source.archived_code_executed===false&&source.native_executed===false&&source.Torch_executed===false,"complete original source admission scope");
need(same(Object.keys(source.complete_inputs).sort(),Object.keys(lock.files).sort())&&same(source.lock.identity,pin(producerFiles[NS+"source-lock.json"])),"full actual producer source census and lock");
for(const [name,want]of Object.entries(lock.files))need(same(source.complete_inputs[name].identity,want),"entire actual source-admission file pin "+name);
const before={},after={};
for(const name of ["run","jobs","artifacts","artifact"]){before[name]=json(text("official-before/"+name+".json"));after[name]=json(text("official-after/"+name+".json"));}
originalMetadata(before.run,before.jobs,before.artifacts,before.artifact);
originalMetadata(after.run,after.jobs,after.artifacts,after.artifact);
need(same(before,after),"all original official values unchanged before and after receipt");
need(same(receipt.complete_original_metadata.complete_original_steps,c.complete_original_steps)&&same(receipt.complete_original_metadata.complete_fixed_artifact,c.complete_fixed_artifact)&&same(receipt.complete_original_metadata.complete_original_artifacts,c.complete_original_artifacts),"all original summary metadata retains complete source snapshots");
need(Array.isArray(plan.parts)&&plan.parts.length===3,"three exact complete ZIP parts");
const zip=new Uint8Array(c.zip.bytes),savedParts=[];let at=0;
for(let i=0;i<3;i++){
const p=plan.parts[i],name="zip/part-"+String(i).padStart(3,"0")+".bin",raw=streams.get(name),length=[675000,675000,382762][i];
need(Object.keys(p).sort().join(",")==="end,identity,offset,ordinal,path"&&p.ordinal===i&&p.path===name&&p.offset===at&&p.end===at+length&&raw.length===length&&same(pin(raw),p.identity),"entire original contiguous ZIP part");
zip.set(raw,at);const copy=new Uint8Array(raw),size=p.identity.bytes,hash=p.identity.sha256;
const saved=await saveZipPart(JSON.parse(JSON.stringify(p)),copy);
need(copy.length===size&&U.digest(copy)===hash,"save callback cannot mutate the received original part");
need(saved&&saved.complete_immutable_readback===true&&saved.identity&&saved.identity.bytes===size&&saved.identity.sha256===hash,"whole original part independently saved and reread");
savedParts.push(JSON.parse(JSON.stringify(saved)));at=p.end;
}
need(at===zip.length&&same(pin(zip),c.zip),"whole fixed original application ZIP reconstructed exactly");
const z=Z.inspect(zip,{whole:c.zip,expected_entry_count:2,limits:{maximum_entries:2,maximum_member_bytes:268435456,maximum_total_expanded_bytes:536870912,allow_directory_entries:false,allowed_opaque_extra_ids:[0x5455,0x7875,0x000a]}});
need(same(z.entries.map(v=>v.name).sort(),["complete-archive.json","complete-evidence.tar.gz"]),"exact original two ZIP members");
const values=new Map(),memberProofs=[];
for(const row of z.entries){const got=Z.member(zip,z,row.ordinal);values.set(row.name,got.bytes);memberProofs.push(got.receipt);}
need(same(pin(values.get("complete-evidence.tar.gz")),c.gzip)&&values.get("complete-archive.json").length<=16777216&&same(pin(values.get("complete-archive.json")),receipt.complete_original_archive_manifest),"original complete gzip and whole manifest identities");
const manifestRaw=UTF8.decode(values.get("complete-archive.json")),originalFiles=new Map();
const tar=await T.receive(values.get("complete-evidence.tar.gz"),manifestRaw,c.gzip,receipt.complete_original_TAR,async(row,bytes)=>{
if(row.path.endsWith(".json")||/^[ab]\/observed\/native\/[0-9]{2}\/(?:requests\.frames\.bin|responses\.frames\.bin|stderr\.bin|stdout-after-eof\.bin)$/.test(row.path))originalFiles.set(row.path,new Uint8Array(bytes));
return {path:row.path,identity:{...row.identity},complete_original_bytes_saved:true,storage:"inside the three fully reread immutable original ZIP parts",whole_original_ZIP:c.zip,complete_TAR:receipt.complete_original_TAR,original_TAR_payload_offset:row.payload_offset,independent_standalone_member_blob_claimed:false};
});
need(same(pin(zip),c.zip),"whole ZIP unchanged after all original file reads");
function originalJSON(name){need(originalFiles.has(name),"complete archived JSON "+name);return json(UTF8.decode(originalFiles.get(name)));}
const rootReport=originalJSON("run.json"),applicationContract=json(producerFiles[NS+"original_application_contract.json"]),fixture=json(producerFiles[NS+"original-cases.json"]);
need(rootReport.schema==="heptatorch.main3777-adam-order.actual-double-cold-public16.v1"&&rootReport.status==="INCOMPLETE_OR_FAILED"&&rootReport.application_attempted===true&&same(rootReport.source,applicationContract.source)&&rootReport.qualification==="HOLD"&&rootReport.historical_reference_reexecuted===false,"whole actual original application failure and source");
const caseResults=[],caseReceipts=[];
for(const side of ["a","b"]){
const config=originalJSON(side+"/source/native/production-binding.json"),observed=originalJSON(side+"/observed/native/report.json"),sideManifest=originalJSON(side+"/source/native/native-source-manifest.json");
need(same(config.source,applicationContract.source)&&same(config.native,sideManifest.native)&&same(observed.source,applicationContract.source)&&same(observed.native,config.native)&&observed.current_cold_side===side&&observed.status==="FAIL_PUBLIC_NATIVE"&&observed.cases===16,"complete original failed image side source and actual identity");
need(same(pin(originalFiles.get(side+"/source/native/cases.json")),applicationContract.fixed_case_source)&&same(sideManifest.files["cases.json"],applicationContract.fixed_case_source),"entire original archived fixture identity");
for(let ordinal=0;ordinal<16;ordinal++){
const base=side+"/observed/native/"+String(ordinal).padStart(2,"0")+"/",suffixes=["requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json","frames.json","report.json"],files={},missing=[];
for(const suffix of suffixes){const path=base+suffix;if(originalFiles.has(path))files[suffix]=new Uint8Array(originalFiles.get(path));else missing.push(path);}
let detailed;
if(missing.length)detailed={schema:"heptatorch.adam16.actual50498695624.missing-original-case.v1",status:"MISSING_ORIGINAL_CASE_FILES",side,ordinal,original_case_name:fixture.cases[ordinal].name,missing,actual_frames:null,actual_case_status:null,numeric_failure_cause:null};
else {
try{
detailed=W.receive({request_bytes:files["requests.frames.bin"],response_bytes:files["responses.frames.bin"],stderr_bytes:files["stderr.bin"],stdout_after_eof_bytes:files["stdout-after-eof.bin"],transport_raw:UTF8.decode(files["transport.json"]),frames_raw:UTF8.decode(files["frames.json"]),report_raw:UTF8.decode(files["report.json"])});
need(detailed.original_case_name===fixture.cases[ordinal].name&&same(detailed.complete_original_transport.native,config.native),"case name and actual side image match original full fixture/config");
}catch(error){detailed={schema:"heptatorch.adam16.actual50498695624.case-reader-failure.v1",status:"FAIL_READER_RETAINED",side,ordinal,original_case_name:fixture.cases[ordinal].name,error:String(error.stack||error),complete_original_case_report:json(UTF8.decode(files["report.json"])),numeric_failure_cause:null,original_artifact_unchanged:true};}
}
const actualPins=frozenCopy(Object.fromEntries(Object.entries(files).map(([n,b])=>[n,pin(b)])));
const callbackFiles=Object.freeze(Object.fromEntries(Object.entries(files).map(([name,bytes])=>[name,new Uint8Array(bytes)])));
const saved=await onCase(Object.freeze({side,ordinal,original_case:frozenCopy(fixture.cases[ordinal]),original_raw_files:callbackFiles,complete_original_file_identities:frozenCopy(actualPins),interpretation:frozenCopy(detailed),whole_original_ZIP:frozenCopy(c.zip),original_image:frozenCopy(config.native)}));
for(const [name,want]of Object.entries(actualPins))need(same(pin(files[name]),want)&&same(pin(callbackFiles[name]),want),"complete original case callback cannot change "+base+name);
need(saved&&saved.complete_case_source_saved===true&&same(saved.complete_original_file_identities,actualPins),"complete original case receipt retained");
caseReceipts.push(frozenCopy(saved));
caseResults.push({side,ordinal,original_case_name:fixture.cases[ordinal].name,reader_status:detailed.status,original_case_status:detailed.original_case_status??detailed.complete_original_case_report?.status??null,complete_request_frames:detailed.complete_request_frames??null,complete_response_frames:detailed.complete_response_frames??null,original_successful_journal_frames:detailed.original_successful_journal_frames??null,original_case_error:detailed.original_case_error??detailed.complete_original_case_report?.error??null,first_native_nonzero_response:detailed.first_native_nonzero_response??null,reader_error:detailed.error??null,missing_original_files:missing});
for(const suffix of suffixes)originalFiles.delete(base+suffix);
}
}
return {schema:"heptatorch.adam16.actual50498695624.complete-host-receipt.v1",status:"PASS_COMPLETE_ORIGINAL_ZIP_AND_CASE_RECEIPT_ONLY",
receiving_official:officialProof,complete_stdout_ledger:ledger,complete_ledger_identity:ledgerPin,
complete_streams:streamProofs,complete_original_official_before:before,complete_original_official_after:after,
complete_original_part_receipts:savedParts,whole_original_ZIP:c.zip,whole_ZIP_structure:z,complete_ZIP_member_readbacks:memberProofs,complete_original_gzip_TAR:tar,
complete_original_application_report:rootReport,complete_case_population:caseResults,complete_case_receipts:caseReceipts,
case_reader_passes:caseResults.filter(v=>v.reader_status==="PASS_COMPLETE_ORIGINAL_WIRE_INTERPRETATION_ONLY").length,
case_reader_failures:caseResults.filter(v=>v.reader_status==="FAIL_READER_RETAINED").length,
cases_with_missing_original_files:caseResults.filter(v=>v.missing_original_files.length).length,
original_application_qualification:"HOLD",original_run_and_job_conclusion:"failure",numeric_root_cause_proven:false,
new_Python_native_or_Torch_execution:false,original_failure_reclassified:false};
}
return Object.freeze({receive,originalMetadata});
}