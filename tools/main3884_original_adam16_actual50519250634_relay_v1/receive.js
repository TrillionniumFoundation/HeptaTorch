function createOriginal16Current3884ReceiptHost(U,UTF8,codec,parseJSON,streamSHA,createChunks,createTar,createWire,producerFiles){
"use strict";
const need=(ok,label)=>{if(!ok)throw Error("fixed successful3884 original16 host: "+label);};
const pin=raw=>U.identity(raw);
const json=raw=>{const result=parseJSON(raw);need(result.stats.complete_parse&&result.stats.duplicate_keys_rejected,"entire lossless JSON");return result.value;};
const normalize=v=>Array.isArray(v)?v.map(normalize):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,normalize(v[k])])):v;
const same=(a,b)=>JSON.stringify(normalize(a))===JSON.stringify(normalize(b));
const canonical=v=>JSON.stringify(normalize(v),null,2)+"\n";
const frozenCopy=value=>{const copy=JSON.parse(JSON.stringify(value));function freeze(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))freeze(x);Object.freeze(v);}return v;}return freeze(copy);};
const C=createChunks(U.identity,codec,parseJSON,streamSHA),T=createTar(codec,UTF8,U,parseJSON),W=createWire(U,UTF8,parseJSON);
const NS="tools/main3884_original_adam16_actual50519250634_relay_v1/";
const WF=".github/workflows/hia-main3884-original-adam16-actual50519250634-relay.yml";
const FAMILY="heptatorch.main3884.original-adam16.actual50519250634";
const c=json(producerFiles[NS+"source-contract.json"]),lock=json(producerFiles[NS+"source-lock.json"]),workflow=json(producerFiles[WF]);
need(c.schema===FAMILY+".fixed-inner-archive-relay.v1"&&c.namespace===NS.split("/").at(-2)&&same(c.windows,[0,1]),"one complete fixed current source contract");
need(same(Object.keys(producerFiles).sort(),[...Object.keys(lock.files).map(n=>NS+n),NS+"source-lock.json",WF].sort()),"every complete producer source and no extra input");
for(const[name,wanted]of Object.entries(lock.files))need(same(pin(producerFiles[NS+name]),wanted),"complete current producer source "+name);
need(same(c.files,Object.fromEntries(Object.entries(lock.files).filter(([n])=>n!=="source-contract.json"))),"whole contract and source lock agree");
const wfPins=workflow.jobs.relay.steps[1].run.match(/pins=([\s\S]*?)\nfields=/);need(wfPins,"exact original workflow source-pin statement");
const declared=JSON.parse(wfPins[1]);need(same(Object.keys(declared).sort(),[...Object.keys(lock.files).map(n=>NS+n),NS+"source-lock.json"].sort()),"every workflow source pin");
for(const[path,wanted]of Object.entries(declared))need(same(pin(producerFiles[path]),wanted),"complete workflow-pinned source "+path);
const shared=["gzip-plan.json","receipt-summary.json","source-admission.json",...["official-before","official-after"].flatMap(s=>["run","jobs","artifacts","artifact"].map(n=>s+"/"+n+".json"))];
const metadata=["complete-members/complete-archive.json","complete-members/complete-export-plan.json","complete-members/export-result.json","outer-ZIP-readback.json","outer-TAR-readback.json","inner-TAR-readback.json","original-case-file-availability.json","inner-selected/run.json",...c.outer_selected_paths.filter(n=>n!==c.inner_gzip_path).map(n=>"selected-originals/"+n)];
function originalMetadata(r,j,a,one){
need(r.id===c.run_id&&r.head_sha===c.run_head&&r.repository.full_name===c.repository&&r.head_repository.full_name===c.repository&&r.repository.id===c.repository_id&&r.head_repository.id===c.repository_id&&r.workflow_id===c.workflow_id&&r.run_attempt===1&&r.event==="push"&&r.head_branch===c.branch&&r.path===c.original_workflow&&r.status==="completed"&&r.conclusion==="success","exact original successful run");
need(j.total_count===1&&j.jobs.length===1,"whole original single-job page");const job=j.jobs[0];
need(job.id===c.job_id&&job.run_id===r.id&&job.head_sha===c.run_head&&job.run_attempt===1&&job.name==="native"&&job.head_branch===c.branch&&job.status==="completed"&&job.conclusion==="success"&&same(job.steps,c.complete_original_steps),"entire exact original successful job and all step records");
need(a.total_count===1&&a.artifacts.length===1&&same(a.artifacts,c.complete_original_artifacts)&&same(one,c.complete_fixed_artifact)&&same(a.artifacts[0],one),"complete original one-artifact page and direct record");
need(one.id===c.artifact_id&&one.name===c.artifact_name&&one.size_in_bytes===c.zip.bytes&&one.digest==="sha256:"+c.zip.sha256&&one.expired===false&&one.workflow_run.id===c.run_id&&one.workflow_run.head_sha===c.run_head&&one.workflow_run.repository_id===c.repository_id&&one.workflow_run.head_repository_id===c.repository_id&&one.workflow_run.head_branch===c.branch,"exact whole outer original ZIP and producing lineage");
}
function official(capture,expected){
need(expected&&Number.isSafeInteger(expected.run)&&expected.run>0&&typeof expected.head==="string"&&/^[0-9a-f]{40}$/.test(expected.head)&&expected.attempt===1&&Number.isSafeInteger(expected.workflow)&&expected.workflow>0&&same(Object.keys(expected.jobs||{}).sort(),["0","1"])&&Object.values(expected.jobs).every(v=>Number.isSafeInteger(v)&&v>0)&&expected.jobs[0]!==expected.jobs[1],"subsequently frozen actual two-job relay tuple, never a draft null");
for(const name of ["runRaw","jobsRaw","artifactsRaw"])need(typeof capture[name]==="string","entire official current "+name);
need(capture.logs&&same(Object.keys(capture.logs).sort(),["0","1"])&&Object.values(capture.logs).every(v=>typeof v==="string"),"both whole current window logs");
const run=json(capture.runRaw),jobs=json(capture.jobsRaw),artifacts=json(capture.artifactsRaw);
need(run.id===expected.run&&run.head_sha===expected.head&&run.run_attempt===1&&run.workflow_id===expected.workflow&&run.path===WF&&run.event==="push"&&run.head_branch===c.branch&&run.repository.full_name===c.repository&&run.repository.id===c.repository_id&&run.head_repository.full_name===c.repository&&run.head_repository.id===c.repository_id&&run.status==="completed"&&run.conclusion==="success","complete successful current readonly relay run");
need(jobs.total_count===2&&jobs.jobs.length===2&&new Set(jobs.jobs.map(v=>v.id)).size===2,"whole two-job receiving page");
need(artifacts.total_count===2&&artifacts.artifacts.length===2&&new Set(artifacts.artifacts.map(v=>v.id)).size===2,"whole two-artifact receiving page");
const pairs=[];
for(const window of [0,1]){
const job=jobs.jobs.find(v=>v.id===expected.jobs[window]);
need(job&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===expected.head&&job.name==="window-"+window&&job.head_branch===c.branch&&job.status==="completed"&&job.conclusion==="success","exact actual successful readonly window job");
const names=["Set up job",...workflow.jobs.relay.steps.map(v=>v.name),"Post "+workflow.jobs.relay.steps[0].name,"Complete job"];
need(same(job.steps.map(v=>v.name),names)&&job.steps.every(v=>v.status==="completed"&&v.conclusion==="success"&&v.started_at&&v.completed_at),"every actual readonly window step");
const found=artifacts.artifacts.filter(v=>v.name==="main3884-original16-inner-"+expected.run+"-1-"+window);
need(found.length===1,"one finalized window evidence archive");const a=found[0];
need(Number.isSafeInteger(a.id)&&a.id>0&&Number.isSafeInteger(a.size_in_bytes)&&a.size_in_bytes>0&&/^sha256:[0-9a-f]{64}$/.test(a.digest)&&a.expired===false&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha&&a.workflow_run.repository_id===c.repository_id&&a.workflow_run.head_repository_id===c.repository_id&&a.workflow_run.head_branch===c.branch,"complete window artifact association");
pairs.push({window,job,artifact:a,log_identity:pin(capture.logs[window])});
}
return {receiving_run:run,complete_receiving_windows:pairs,complete_raw_inputs:{run:pin(capture.runRaw),jobs:pin(capture.jobsRaw),artifacts:pin(capture.artifactsRaw),logs:Object.fromEntries([0,1].map(w=>[w,pin(capture.logs[w])]))},new_receiving_artifact_ZIPs_downloaded:false};
}

async function decodeWindow(logRaw,window,onMetadata){
const rows=C.records(logRaw);
function one(status){const out=rows.filter(r=>r.value.status===status);need(out.length===1,"one complete actual status "+status);return out[0];}
const begin=one("BEGIN_FIXED_CURRENT3884_ORIGINAL16_RELAY"),end=one("END_FIXED_CURRENT3884_ORIGINAL16_RELAY"),terminal=one("PASS_COMPLETE_ORIGINAL16_INNER_RELAY_WINDOW");
const ledger=end.value.complete_population,ledgerPin=pin(canonical(ledger));
need(ledger.schema===FAMILY+".stdout-complete-window.v1"&&ledger.status==="PASS_COMPLETE_ORIGINAL16_INNER_RELAY_WINDOW"&&ledger.window===window&&same(ledger.windows,[0,1])&&same(ledger.all_limits,c.limits)&&ledger.producing_run===c.run_id&&ledger.producing_job===c.job_id&&ledger.producing_head===c.run_head&&ledger.producing_attempt===1&&ledger.artifact_id===c.artifact_id&&same(ledger.whole_outer_ZIP,c.zip)&&same(ledger.whole_inner_gzip,c.inner_gzip),"complete exact window source and scope");
need(ledger.original_run_conclusion==="success"&&ledger.original_job_conclusion==="success"&&ledger.historical_failed_run_reclassified===false&&ledger.native_or_Torch_reexecuted===false&&ledger.single_global_four_MiB_claimed===false&&ledger.qualification==="TRANSPORT_ONLY","complete window never transfers historical success or broadens one global cap");
need(same(ledgerPin,begin.value.complete_ledger)&&same(ledgerPin,end.value.complete_ledger)&&same(ledgerPin,terminal.value.complete_stdout_ledger)&&begin.value.window===window&&end.value.window===window&&terminal.value.window===window&&begin.line<end.line&&end.line<terminal.line,"complete BEGIN/chunks/END/terminal and ledger identity");
need(terminal.value.archive_received===true&&terminal.value.complete_inner_file_count===314&&same(terminal.value.whole_inner_gzip,c.inner_gzip)&&same(terminal.value.whole_outer_ZIP,c.zip)&&terminal.value.native_executed===false&&terminal.value.Torch_executed===false&&terminal.value.application_semantics_reexecuted===false&&terminal.value.historical_failed_run_reclassified===false&&terminal.value.single_global_four_MiB_claimed===false&&terminal.value.qualification==="TRANSPORT_ONLY","whole actual terminal retains all transport boundaries");
need(Array.isArray(ledger.complete_streams)&&ledger.stream_count===ledger.complete_streams.length&&begin.value.stream_count===ledger.stream_count&&ledger.complete_streams[0].member==="window-plan.json","one complete window index followed by every declared stream");
const allowed=new Set(ledger.complete_streams.map(v=>v.member));
need(allowed.size===ledger.complete_streams.length,"all declared stream names unique");
const binary=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"||Object.hasOwn(r.value,"encoded")||Object.hasOwn(r.value,"original_member"));
need(binary.every(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&allowed.has(r.value.original_member)&&r.line>begin.line&&r.line<end.line),"no ignored extra or malformed original binary record");
let encoded=0;for(const r of binary)encoded+=r.value.encoded.length;
need(encoded===ledger.total_encoded_characters&&encoded<=4194304&&binary.length===ledger.chunk_count,"entire per-window encoded cap, including its index, and complete chunk census");
const streams=new Map(),streamProofs=[];
let last=begin.line;
for(const info of ledger.complete_streams){
const decoded=C.decodeChunks(rows,info.member,info.role,info.complete_identity,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:1048576});
need(decoded.chunks.length===info.chunk_count&&same(decoded.proof.compressed_identity,info.compressed_identity)&&decoded.chunks.reduce((n,r)=>n+r.value.encoded.length,0)===info.encoded_characters&&last<decoded.chunks[0].line,"each entire original stream identity and exact stream order");
last=decoded.chunks.at(-1).line;streams.set(info.member,decoded.bytes);streamProofs.push(decoded.proof);
}
need(last<end.line,"all whole stream bytes precede the complete EOF ledger");
const planRaw=UTF8.decode(streams.get("window-plan.json")),plan=json(planRaw);
need(same(pin(planRaw),ledger.complete_plan)&&ledger.complete_streams[0].role==="complete-original16-inner-window-index","whole lossless population index");
need(plan.schema===FAMILY+".complete-window-plan.v1"&&plan.window===window&&same(plan.windows,[0,1])&&same(plan.per_window_limits,c.limits)&&plan.producing_run===c.run_id&&plan.producing_job===c.job_id&&plan.producing_head===c.run_head&&plan.producing_attempt===1&&plan.artifact_id===c.artifact_id&&same(plan.whole_outer_ZIP,c.zip)&&same(plan.whole_inner_gzip,c.inner_gzip)&&plan.single_global_four_MiB_claimed===false&&plan.archived_code_executed===false&&plan.new_application_qualification_claimed===false&&plan.qualification==="TRANSPORT_ONLY","complete actual window index bindings");
const names=(window===0?c.planned_part_lengths.map((_,i)=>"gzip/part-"+String(i).padStart(3,"0")+".bin"):metadata).concat(shared);
need(plan.whole_file_count===names.length&&Array.isArray(plan.complete_files)&&same(plan.complete_files.map(v=>v.path),names)&&names.length<=c.limits.maximum_selected_file_count,"all exact original files in this window and original file-count cap");
const files=new Map(),savedMetadata=[],expectedParts=[];let total=0;
for(const f of plan.complete_files){
need(f.identity&&Number.isSafeInteger(f.identity.bytes)&&f.identity.bytes>=0&&f.identity.bytes<=c.limits.maximum_member_bytes&&/^[0-9a-f]{64}$/.test(f.identity.sha256)&&Array.isArray(f.parts)&&f.parts.length>0,"complete bounded file identity and interval map");
const full=new Uint8Array(f.identity.bytes);let at=0;
for(let i=0;i<f.parts.length;i++){
const p=f.parts[i],name="reports/"+f.path+".part-"+String(i).padStart(4,"0")+".bin",raw=streams.get(name);
need(p.member===name&&p.role==="complete-original16-inner-relay-file-part"&&p.ordinal===i&&p.start===at&&Number.isSafeInteger(p.end)&&p.end>=at&&p.end-at<=900000&&raw instanceof Uint8Array&&raw.length===p.end-at&&same(pin(raw),p.complete_identity)&&(p.end>at||full.length===0&&f.parts.length===1),"all exact contiguous whole-file part intervals");
need(p.end<=full.length,"part remains inside exact whole file");full.set(raw,at);at=p.end;expectedParts.push(p);
}
need(at===full.length&&same(pin(full),f.identity),"entire original file EOF and full SHA256");
const phys=f.current_received_physical;
need(phys&&same(Object.keys(phys).sort(),["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort())&&phys.st_size===full.length&&phys.st_nlink===1&&Number.isSafeInteger(phys.st_mode)&&(phys.st_mode&61440)===32768,"full current receiver physical record, not substituted historical metadata");
files.set(f.path,full);total+=full.length;
if(!f.path.startsWith("gzip/")){
const wanted={bytes:f.identity.bytes,sha256:f.identity.sha256},copy=new Uint8Array(full);
const saved=await onMetadata(frozenCopy({window,path:f.path,identity:wanted,current_received_physical:phys,original_physical_not_reclassified:true}),copy);
need(same(pin(copy),wanted)&&same(pin(full),wanted),"metadata callback cannot mutate original full bytes");
need(saved&&saved.complete_immutable_readback===true&&same(saved.identity,wanted),"every complete metadata file durably reread");
savedMetadata.push(frozenCopy(saved));
}
}
need(same(ledger.complete_streams.slice(1),expectedParts)&&total===plan.whole_raw_bytes&&ledger.whole_raw_bytes===total+pin(planRaw).bytes&&ledger.whole_raw_bytes<=c.limits.maximum_total_export_bytes,"all stream/file populations, original raw cap and exact byte census");
const get=name=>{need(files.has(name),"complete actual metadata "+name);return json(UTF8.decode(files.get(name)));};
const source=get("source-admission.json"),receipt=get("receipt-summary.json"),gzipPlan=get("gzip-plan.json");
need(source.schema===FAMILY+".relay-source-admission.v1"&&source.status==="PASS_COMPLETE_FIXED_RELAY_SOURCES_ONLY"&&source.all_fixed_source_bytes_compiled===true&&source.original_snapshot_metadata_preserved===true&&source.archived_code_executed===false&&source.native_executed===false&&source.Torch_executed===false&&same(Object.keys(source.complete_inputs).sort(),Object.keys(lock.files).sort())&&same(source.lock.identity,pin(producerFiles[NS+"source-lock.json"])),"entire actual admitted producer source and original execution boundary");
for(const[name,want]of Object.entries(lock.files))need(same(source.complete_inputs[name].identity,want),"each complete actual producer input "+name);
const before={},after={};for(const n of ["run","jobs","artifacts","artifact"]){before[n]=get("official-before/"+n+".json");after[n]=get("official-after/"+n+".json");}
originalMetadata(before.run,before.jobs,before.artifacts,before.artifact);originalMetadata(after.run,after.jobs,after.artifacts,after.artifact);need(same(before,after),"all original official metadata unchanged across this complete read");
need(receipt.schema===FAMILY+".complete-inner-archive-receipt.v1"&&receipt.status==="PASS_COMPLETE_ORIGINAL16_NESTED_ARCHIVE_BYTES_ONLY"&&same(receipt.whole_outer_ZIP,c.zip)&&same(receipt.whole_outer_gzip,c.outer_gzip)&&same(receipt.whole_inner_gzip,c.inner_gzip)&&receipt.complete_outer_count===4308&&receipt.complete_inner_count===314&&receipt.all_outer_and_inner_headers_payloads_and_EOF_verified===true&&receipt.every_original_inner_file_preserved_in_gzip===true&&receipt.no_archived_code_executed===true&&receipt.native_or_Torch_reexecuted===false&&receipt.actual_case_results_decoded===false&&receipt.new_numeric_qualification_claimed===false&&receipt.historical_failed_run_reclassified===false&&receipt.qualification==="TRANSPORT_ONLY","whole nested producer custody retains original-only scope");
need(same(receipt.complete_original_metadata.complete_original_steps,c.complete_original_steps)&&same(receipt.complete_original_metadata.complete_fixed_artifact,c.complete_fixed_artifact)&&same(receipt.complete_original_metadata.complete_original_artifacts,c.complete_original_artifacts),"complete selected original metadata, not a summary replacement");
need(gzipPlan.schema===FAMILY+".complete-inner-gzip-parts.v1"&&gzipPlan.status==="PASS_COMPLETE_ORIGINAL_INNER_GZIP_PARTS_ONLY"&&gzipPlan.producing_run===c.run_id&&gzipPlan.producing_job===c.job_id&&gzipPlan.producing_head===c.run_head&&gzipPlan.producing_attempt===1&&gzipPlan.artifact_id===c.artifact_id&&same(gzipPlan.whole_outer_ZIP,c.zip)&&same(gzipPlan.whole_outer_gzip,c.outer_gzip)&&same(gzipPlan.whole_inner_gzip,c.inner_gzip)&&gzipPlan.original_complete_file_count===314&&gzipPlan.earlier_failures_reclassified===false&&gzipPlan.native_or_Torch_reexecuted===false&&gzipPlan.qualification==="TRANSPORT_ONLY","whole fixed original gzip interval plan");
return {window,files,plan,ledger,ledger_identity:ledgerPin,receipt,gzipPlan,source,before,after,complete_streams:streamProofs,complete_saved_metadata:savedMetadata};
}

function auditCustody(window){
const get=name=>{need(window.files.has(name),"complete original custody report "+name);return json(UTF8.decode(window.files.get(name)));};
const receipt=window.receipt;
const names=metadata.concat(shared.filter(n=>n!=="gzip-plan.json"&&n!=="receipt-summary.json"));
need(same(Object.keys(receipt.complete_metadata_export_bindings).sort(),names.slice().sort()),"complete metadata receipt population, without absent-file defaults");
for(const name of names){
const wanted=receipt.complete_metadata_export_bindings[name],found=window.plan.complete_files.find(v=>v.path===name);
need(found&&same(wanted.identity,found.identity)&&same(wanted.current_received_physical,found.current_received_physical)&&same(pin(window.files.get(name)),wanted.identity),"every complete metadata binding and its current receiving physical fields "+name);
}
const outer=get("complete-members/complete-archive.json"),zip=get("outer-ZIP-readback.json"),tar=get("outer-TAR-readback.json"),inner=get("selected-originals/"+c.inner_manifest_path),innerProof=get("inner-TAR-readback.json");
need(same(pin(window.files.get("complete-members/complete-archive.json")),receipt.complete_outer_manifest)&&same(pin(window.files.get("selected-originals/"+c.inner_manifest_path)),receipt.complete_inner_manifest),"entire original outer and inner manifests");
need(zip.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&same(zip.ZIP,c.zip)&&zip.member_count===4&&same(Object.keys(zip.complete_members).sort(),c.outer_zip_names)&&zip.complete_ZIP_received===true&&zip.all_member_names_modes_offsets_sizes_and_CRC_verified===true&&zip.every_compressed_member_through_deflate_EOF===true&&zip.every_retained_member_rehashed_in_full===true&&zip.archived_code_executed===false&&zip.compiler_executed===false&&zip.native_executed===false&&zip.actual_Torch_executed===false&&zip.original_failure_reclassified===false,"entire original outer ZIP reader report");
need(same(zip.complete_members["complete-evidence.tar.gz"].identity,c.outer_gzip),"fixed outer gzip member");
for(const name of ["complete-archive.json","complete-export-plan.json","export-result.json"])need(same(zip.complete_members[name].identity,pin(window.files.get("complete-members/"+name))),"whole original outer ZIP metadata member "+name);
need(outer.schema==="heptatorch.main3884.streamed-linker.complete-attempted-native-evidence-archive.v1"&&outer.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&same(outer.archive,c.outer_gzip)&&Array.isArray(outer.complete_files)&&outer.complete_files.length===4308&&outer.independent_every_payload_readback===true&&outer.all_original_payloads_unchanged===true&&outer.earlier_failure_conclusions_changed===false&&outer.application_executed===false&&outer.Torch_executed===false&&outer.runtime_qualified===false&&outer.qualification==="HOLD","original outer custody retains the exact build-only report scope");
function proofRows(manifest,proof,count,expectedGzip,expectedTAR){
need(proof.status==="PASS_COMPLETE_ORIGINAL_TAR_BYTES"&&proof.original_file_count===count&&proof.whole_payloads_read===count&&proof.all_headers_and_PAX_bytes_equal===true&&proof.all_payload_SHA256_equal===true&&proof.complete_TAR_EOF===true&&proof.complete_selected_independent_readbacks===true&&same(proof.original_archive_identity,expectedGzip)&&same(proof.complete_gzip_identity,expectedGzip)&&same(proof.complete_materialized_TAR_identity,expectedTAR)&&proof.exact_uncompressed_tar_bytes===expectedTAR.bytes&&Array.isArray(proof.complete_original_files)&&proof.complete_original_files.length===count,"every complete original TAR report field");
let at=0,previous=null;const full={};
for(let i=0;i<count;i++){
const row=manifest.complete_files[i],r=proof.complete_original_files[i];
need(row&&typeof row.path==="string"&&row.path&&!row.path.startsWith("/")&&!/[\0\\]/.test(row.path)&&row.path.split("/").every(n=>n&&n!=="."&&n!=="..")&&(previous===null||previous<row.path)&&Number.isSafeInteger(row.identity.bytes)&&row.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(row.identity.sha256)&&Number.isSafeInteger(row.mode)&&row.mode>=0&&row.mode<=4095,"every exact canonical original file row");
const header=T.originalHeader(row.path,row.identity.bytes,row.mode),hex=Array.from(header,v=>v.toString(16).padStart(2,"0")).join(""),pad=(512-row.identity.bytes%512)%512;
need(r.path===row.path&&same(r.original_identity,row.identity)&&r.original_mode===row.mode&&same(r.original_physical,row.physical)&&r.archive_header_offset===at&&r.complete_header_hex===hex&&r.payload_offset===at+header.length&&r.payload_bytes===row.identity.bytes&&r.alignment_bytes===pad&&r.next_offset===at+header.length+row.identity.bytes+pad,"complete current reader source-derived PAX header/interval and original physical metadata "+row.path);
at=r.next_offset;previous=row.path;full[row.path]=row;
}
const total=Math.ceil((at+1024)/10240)*10240;
need(total===expectedTAR.bytes&&total<=8589934592&&proof.complete_zero_end_and_record_padding_bytes===total-at&&proof.complete_materialized_TAR_physical.st_size===total,"full original extent/end padding and recorded complete materialization");
return full;
}
const outerRows=proofRows(outer,tar,4308,c.outer_gzip,receipt.complete_outer_TAR);
need(same(receipt.complete_outer_selected_rows,Object.fromEntries(c.outer_selected_paths.map(name=>[name,outerRows[name]])))&&same(tar.selected_complete_originals,Object.fromEntries(c.outer_selected_paths.map(name=>[name,outerRows[name].identity]))),"entire selected outer row map");
for(const name of c.outer_selected_paths)if(name!==c.inner_gzip_path)need(same(pin(window.files.get("selected-originals/"+name)),outerRows[name].identity),"full original outer selected bytes "+name);
need(same(outerRows[c.inner_gzip_path].identity,c.inner_gzip),"original parent records exact complete inner gzip");
T.parseManifest(UTF8.decode(window.files.get("selected-originals/"+c.inner_manifest_path)));
const innerRows=proofRows(inner,innerProof,314,c.inner_gzip,receipt.complete_inner_TAR);
need(same(innerProof.selected_complete_originals,{"run.json":innerRows["run.json"].identity})&&same(pin(window.files.get("inner-selected/run.json")),innerRows["run.json"].identity),"exact selected inner original run bytes");
const availability=get("original-case-file-availability.json"),fixture=json(producerFiles[NS+"original-cases.json"]);
need(availability.planned_original_case_instances===32&&availability.complete_original_case_file_population.length===32&&availability.original_case_objects_unchanged===true&&availability.actual_case_results_decoded===false&&availability.numeric_failure_cause===null,"entire original case availability, without pretending it is semantic replay");
let atCase=0;
for(const side of ["a","b"])for(let i=0;i<16;i++){
const row=availability.complete_original_case_file_population[atCase++],base=side+"/observed/native/"+String(i).padStart(2,"0")+"/";
const expected=["requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json","frames.json","report.json"].map(n=>base+n);
need(row.side===side&&row.ordinal===i&&row.original_case_name===fixture.cases[i].name&&same(row.complete_available_paths,expected)&&same(row.missing_paths,[])&&expected.every(n=>Object.hasOwn(innerRows,n)),"all32 complete original seven-file instances");
}
return {outer,inner,outerRows,innerRows,outerZIPReport:zip,outerTARReport:tar,innerTARReport:innerProof,
complete_outer_ZIP_bytes_received_in_host:false,outer_payload_SHA_checks_reexecuted_in_host:false,
complete_source_bound_producer_outer_checks_received:true,outer_source_bound_header_and_metadata_fields_recomputed:true};
}

async function receive(capture,expected,savePart,onMetadata,onCase){
need(typeof savePart==="function"&&typeof onMetadata==="function"&&typeof onCase==="function","durable whole-part, whole-metadata and seven-file case callbacks");
const officialProof=official(capture,expected);
const windows=[];
for(const window of [0,1])windows.push(await decodeWindow(capture.logs[window],window,onMetadata));
const a=windows[0],b=windows[1];
need(same(a.gzipPlan,b.gzipPlan)&&same(a.before,b.before)&&same(a.after,b.after),"both fixed windows bind the same entire original interval plan and original official metadata");
for(const name of ["whole_outer_ZIP","whole_outer_gzip","complete_outer_manifest","complete_outer_count","complete_outer_TAR","whole_inner_gzip","complete_inner_manifest","complete_inner_count","complete_inner_TAR","complete_outer_selected_rows"])
 need(same(a.receipt[name],b.receipt[name]),"same complete original source fact across independently received windows "+name);
const custody=auditCustody(b);
need(Array.isArray(a.gzipPlan.parts)&&a.gzipPlan.parts.length===5,"all five fixed original gzip parts");
const gzip=new Uint8Array(c.inner_gzip.bytes),savedParts=[];let at=0;
for(let i=0;i<5;i++){
const p=a.gzipPlan.parts[i],name="gzip/part-"+String(i).padStart(3,"0")+".bin",raw=a.files.get(name),length=c.planned_part_lengths[i];
need(p.ordinal===i&&p.path===name&&p.offset===at&&p.end===at+length&&raw instanceof Uint8Array&&raw.length===length&&same(pin(raw),p.identity),"every exact complete original gzip binary interval");
gzip.set(raw,at);const wanted={bytes:p.identity.bytes,sha256:p.identity.sha256},copy=new Uint8Array(raw);
const saved=await savePart(frozenCopy(p),copy);
need(same(pin(copy),wanted)&&same(pin(raw),wanted),"part callback cannot alter admitted original bytes");
need(saved&&saved.complete_immutable_readback===true&&same(saved.identity,wanted),"whole original binary part independently saved and reread");
savedParts.push(frozenCopy(saved));at=p.end;
}
need(at===gzip.length&&same(pin(gzip),c.inner_gzip),"complete fixed original gzip, never a recreated archive");
const manifestRaw=UTF8.decode(b.files.get("selected-originals/"+c.inner_manifest_path)),originalFiles=new Map();
const tar=await T.receive(gzip,manifestRaw,c.inner_gzip,b.receipt.complete_inner_TAR,async(row,bytes)=>{
originalFiles.set(row.path,new Uint8Array(bytes));
return {path:row.path,identity:{...row.identity},complete_original_bytes_saved:true,
 storage:"inside all five independently reread immutable original gzip parts",whole_original_gzip:c.inner_gzip,
 complete_TAR:b.receipt.complete_inner_TAR,original_TAR_payload_offset:row.payload_offset,
 independent_standalone_member_blob_claimed:false};
});
need(same(pin(gzip),c.inner_gzip)&&tar.original_complete_file_count===314&&originalFiles.size===314,"whole original gzip and all314 complete originals through independent header/CRC/SHA/EOF verification");
function originalJSON(name){need(originalFiles.has(name),"entire original archived JSON "+name);return json(UTF8.decode(originalFiles.get(name)));}
const rootReport=originalJSON("run.json"),app=json(producerFiles[NS+"original_application_contract.json"]),fixture=json(producerFiles[NS+"original-cases.json"]);
need(same(pin(originalFiles.get("run.json")),pin(b.files.get("inner-selected/run.json"))),"entire inner report agrees with independently selected producer bytes");
need(rootReport.schema==="heptatorch.main3884-original-adam16.actual-double-cold-public16.v1"&&rootReport.status==="PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES"&&rootReport.application_attempted===true&&same(rootReport.source,app.source)&&same(rootReport.actual_native,c.actual_native)&&same(rootReport.original_fixed_reference,app.fixed_reference)&&rootReport.historical_reference_reexecuted===false&&rootReport.runtime_image_inherited===false&&rootReport.all_complete_source_inputs_unchanged===true&&rootReport.qualification==="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY"&&rootReport.native_case_processes_actual===32&&rootReport.cycles_actual===256&&rootReport.snapshots_actual===6208&&rootReport.frames_actual===25024,"entire actual original successful application report and its finite scope");
for(const[name,want]of Object.entries(app.reference_observed_files))need(originalFiles.has("historical-reference/"+name)&&same(pin(originalFiles.get("historical-reference/"+name)),want),"every unchanged historical reference original "+name);
need(same(pin(originalFiles.get("historical-reference/actual-provenance/adam-default-step-report.json")),app.fixed_reference),"whole fixed original Torch reference preserved; not rerun");
const outerRun=json(UTF8.decode(b.files.get("selected-originals/run.json"))),cold=json(UTF8.decode(b.files.get("selected-originals/cold/result.json")));
const phases=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"];
need(outerRun.source&&same(outerRun.source,app.source)&&same(outerRun.phases.map(v=>v.phase),phases)&&outerRun.phases.every(v=>v.status==="PASS")&&outerRun.failed_phases.length===0&&outerRun.runtime_qualified===false&&outerRun.application_executed===false&&outerRun.Torch_executed===false&&outerRun.earlier_failure_conclusions_changed===false,"entire native run after its original custody phase, not relabeled as the earlier seven-phase bytes");
need(cold.status==="PASS_EXACT_MAIN3884_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"&&same(cold.source,app.source)&&same(cold.native,c.actual_native)&&cold.functions===3884&&cold.units_per_cold===63&&cold.independently_produced_objects===126&&cold.application_compiler_linker_children===128&&cold.separately_recorded_fresh_linker_children===8&&cold.complete_compared_files.length===130&&cold.application_executed===false&&cold.Torch_executed===false&&cold.runtime_qualified===false,"complete original current cold report and all130 products, without new native qualification");
const caseResults=[],caseReceipts=[],sideReports={};
for(const side of ["a","b"]){
const config=originalJSON(side+"/source/native/production-binding.json"),observed=originalJSON(side+"/observed/native/report.json"),sideManifest=originalJSON(side+"/source/native/native-source-manifest.json"),sourceManifest=originalJSON(side+"/source/source-manifest.json"),initial=originalJSON(side+"/initial-binding.json"),admission=originalJSON(side+"/observed/native/production-admission.json"),resource=originalJSON(side+"/observed/report.json"),comparison=originalJSON(side+"/qualification/report.json");
need(same(config.source,app.source)&&same(config.native,c.actual_native)&&same(config.native,sideManifest.native)&&same(observed.source,app.source)&&same(observed.native,config.native)&&observed.current_cold_side===side&&observed.status==="PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS"&&observed.cases===16&&observed.cycles===128&&observed.snapshots===3104&&observed.frames===12512&&same(observed.failed_cases,[])&&observed.original_observe_body_unchanged===true&&observed.historical_runtime_image_inherited===false&&observed.host_expected_numeric_values_computed===false&&observed.only_public_protocol_used===true&&observed.process_memory_accessed===false&&observed.Torch_executed===false,"entire original observer side and actual current image");
const context={GITHUB_REPOSITORY:c.repository,GITHUB_SHA:c.run_head,GITHUB_REF:"refs/heads/"+c.branch,GITHUB_RUN_ID:String(c.run_id),GITHUB_RUN_ATTEMPT:"1",GITHUB_JOB:"native",GITHUB_WORKFLOW_REF:c.repository+"/"+c.original_workflow+"@refs/heads/"+c.branch};
need(same(config.outer_workflow_context,context)&&same(outerRun.context,context)&&config.image_side===side&&config.native_binding_pending===false&&config.runtime_image_inherited===false,"exact original outer workflow context and current side");
need(same(initial.source,app.source)&&same(initial.native,c.actual_native)&&same(initial.Owner_source,app.Owner_source)&&initial.side===side&&initial.runtime_compiler_linker_children===128&&initial.separate_fresh_linker_native_children===8&&initial.compared_files.length===130&&same(initial.compared_files,cold.complete_compared_files)&&same(config.production.resource_report,initial.current_run)&&same(config.production.paired_report,initial.current_cold)&&same(initial.current_cold,pin(b.files.get("selected-originals/cold/result.json")))&&same(admission,initial),"full original per-side source/image/cold admission and unchanged pre-custody run identity");
const stageBase=side+"/source/";
for(const[relative,origin]of Object.entries(app.staged_source_map))need(originalFiles.has(stageBase+relative)&&same(pin(originalFiles.get(stageBase+relative)),app.files[origin]),"every whole original staged source "+stageBase+relative);
for(const[relative,wanted]of Object.entries(sourceManifest.files))need(originalFiles.has(stageBase+relative)&&same(pin(originalFiles.get(stageBase+relative)),wanted),"entire original source manifest binds each complete file "+relative);
const sourceNames=[...originalFiles.keys()].filter(n=>n.startsWith(stageBase)&&n!==stageBase+"source-manifest.json").map(n=>n.slice(stageBase.length)).sort();
need(same(sourceNames,Object.keys(sourceManifest.files).sort())&&same(sourceManifest.source,app.source)&&same(sourceManifest.native,c.actual_native)&&sourceManifest.image_side===side&&same(sourceManifest.resource_build_report,initial.current_run)&&same(sourceManifest.paired_build_report,initial.current_cold),"complete source-map population and original current build binding");
for(const[relative,wanted]of Object.entries(sideManifest.files))need(originalFiles.has(stageBase+"native/"+relative)&&same(pin(originalFiles.get(stageBase+"native/"+relative)),wanted),"complete original native source map "+relative);
const nativeNames=sourceNames.filter(n=>n.startsWith("native/")&&n!=="native/native-source-manifest.json").map(n=>n.slice(7));
need(same(nativeNames.sort(),Object.keys(sideManifest.files).sort())&&same(pin(originalFiles.get(stageBase+"native/cases.json")),app.fixed_case_source),"whole native-source population and complete original16 fixture");
need(resource.status==="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY"&&same(resource.source,app.source)&&same(resource.native,c.actual_native)&&resource.cases===16&&resource.cycles===128&&resource.snapshots===3104&&resource.frames===12512&&resource.original_resource_limits_unchanged===true&&resource.whole_original_supervisor_preserved===true&&resource.only_public_protocol_used===true&&resource.process_memory_accessed===false&&same(resource.native_report,pin(originalFiles.get(side+"/observed/native/report.json"))),"entire original resource report, never a new process observation");
need(comparison.status==="PASS_ADAM16_EXACT_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC"&&comparison.difference_count===0&&same(comparison.differences,[])&&comparison.cases===16&&comparison.cycles===128&&comparison.counters.snapshots===3104&&comparison.counters.replayed_snapshots===3104&&comparison.counters.field_comparisons===37248&&comparison.counters.replayed_frames===12512&&same(comparison.fixed_reference,app.fixed_reference)&&same(comparison.source,app.source)&&same(comparison.native,c.actual_native)&&comparison.public_fields_compared===12&&comparison.reference_original_fields_archived===14&&same(comparison.policy,app.comparison)&&same(comparison.audit,{process_attempts:0,Torch_import_attempts:0}),"entire archived original comparator report and unchanged exact12/archived14 policy");
sideReports[side]={complete_initial_binding:initial,complete_resource_report:resource,complete_comparison_report:comparison,complete_native_report_identity:pin(originalFiles.get(side+"/observed/native/report.json")),original_pre_custody_run_identity:initial.current_run,post_custody_run_identity:pin(b.files.get("selected-originals/run.json")),pre_custody_run_bytes_reconstructed_here:false};
for(let ordinal=0;ordinal<16;ordinal++){
const base=side+"/observed/native/"+String(ordinal).padStart(2,"0")+"/",suffixes=["requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json","frames.json","report.json"],files={};
for(const suffix of suffixes){need(originalFiles.has(base+suffix),"one of all224 original case files "+base+suffix);files[suffix]=new Uint8Array(originalFiles.get(base+suffix));}
let detailed;
try{
detailed=W.receive({request_bytes:files["requests.frames.bin"],response_bytes:files["responses.frames.bin"],stderr_bytes:files["stderr.bin"],stdout_after_eof_bytes:files["stdout-after-eof.bin"],transport_raw:UTF8.decode(files["transport.json"]),frames_raw:UTF8.decode(files["frames.json"]),report_raw:UTF8.decode(files["report.json"])});
need(detailed.original_case_name===fixture.cases[ordinal].name&&same(detailed.complete_original_case_report.spec,fixture.cases[ordinal])&&same(detailed.complete_original_transport.native,config.native),"entire original case, fixture and actual current side image");
}catch(error){detailed={schema:FAMILY+".case-reader-failure.v1",status:"FAIL_READER_RETAINED",side,ordinal,original_case_name:fixture.cases[ordinal].name,error:String(error.stack||error),complete_original_case_report:json(UTF8.decode(files["report.json"])),original_artifact_unchanged:true};}
const wanted=frozenCopy(Object.fromEntries(Object.entries(files).map(([n,v])=>[n,pin(v)])));
const callbackFiles=Object.freeze(Object.fromEntries(Object.entries(files).map(([n,v])=>[n,new Uint8Array(v)])));
const saved=await onCase(Object.freeze({side,ordinal,original_case:frozenCopy(fixture.cases[ordinal]),original_raw_files:callbackFiles,complete_original_file_identities:frozenCopy(wanted),interpretation:frozenCopy(detailed),whole_original_gzip:frozenCopy(c.inner_gzip),original_image:frozenCopy(config.native)}));
for(const[n,want]of Object.entries(wanted))need(same(pin(files[n]),want)&&same(pin(callbackFiles[n]),want),"case callback cannot alter any complete original case byte "+base+n);
need(saved&&saved.complete_case_source_saved===true&&same(saved.complete_original_file_identities,wanted),"complete original seven-file case independently retained");
caseReceipts.push(frozenCopy(saved));
caseResults.push({side,ordinal,original_case_name:fixture.cases[ordinal].name,reader_status:detailed.status,original_case_status:detailed.original_case_status??detailed.complete_original_case_report?.status??null,complete_request_frames:detailed.complete_request_frames??null,complete_response_frames:detailed.complete_response_frames??null,original_successful_journal_frames:detailed.original_successful_journal_frames??null,unpaired_request_count:detailed.unpaired_request_count??null,unpaired_response_count:detailed.unpaired_response_count??null,native_nonzero_responses:detailed.all_native_nonzero_responses?.length??null,original_case_error:detailed.original_case_error??detailed.complete_original_case_report?.error??null,reader_error:detailed.error??null});
for(const suffix of suffixes)originalFiles.delete(base+suffix);
}
}
const originalProtocolPassed=caseResults.length===32&&caseResults.every(v=>v.reader_status==="PASS_COMPLETE_ORIGINAL_WIRE_INTERPRETATION_ONLY"&&v.original_case_status==="PASS_PUBLIC_NATIVE_OBSERVATION"&&v.original_case_error===null&&v.native_nonzero_responses===0&&v.unpaired_request_count===0&&v.unpaired_response_count===0)&&caseResults.reduce((n,v)=>n+v.complete_request_frames,0)===25024&&caseResults.reduce((n,v)=>n+v.complete_response_frames,0)===25024;
return {schema:FAMILY+".complete-host-receipt.v1",status:originalProtocolPassed?"PASS_COMPLETE_ORIGINAL16_BYTES_AND_ORIGINAL_WIRE_ONLY":"FAIL_ORIGINAL16_WIRE_RETAINED",
receiving_official:officialProof,complete_window_receipts:windows.map(v=>({window:v.window,complete_ledger:v.ledger,complete_ledger_identity:v.ledger_identity,complete_source_admission:v.source,complete_producer_receipt:v.receipt,complete_official_before:v.before,complete_official_after:v.after,complete_streams:v.complete_streams,complete_saved_metadata:v.complete_saved_metadata})),
whole_outer_ZIP:c.zip,whole_inner_gzip:c.inner_gzip,complete_original_gzip_part_receipts:savedParts,
complete_outer_custody_reports:custody,complete_original_inner_gzip_TAR:tar,complete_original_application_report:rootReport,complete_original_side_reports:sideReports,
complete_case_population:caseResults,complete_case_receipts:caseReceipts,case_reader_passes:caseResults.filter(v=>v.reader_status==="PASS_COMPLETE_ORIGINAL_WIRE_INTERPRETATION_ONLY").length,
case_reader_failures:caseResults.filter(v=>v.reader_status==="FAIL_READER_RETAINED").length,complete_inner_original_files:314,complete_case_source_files:224,
original_reported_application_status:rootReport.status,original_reported_application_qualification:rootReport.qualification,
original_run_and_job_conclusion:"success",historical_c55d_original16_failure_reclassified:false,
new_Python_native_or_Torch_execution:false,new_mathematical_comparison_executed:false,
all_original_numeric_and_reference_bytes_preserved:true,independent_new_numeric_qualification_claimed:false,
single_global_four_MiB_claimed:false,qualification:"COMPLETE_ORIGINAL_BYTES_AND_PROTOCOL_ONLY"};
}
return Object.freeze({receive,official,originalMetadata});
}
