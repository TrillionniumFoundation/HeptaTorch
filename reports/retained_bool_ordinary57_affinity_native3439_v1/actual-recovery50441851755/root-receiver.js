function receiveNative3439RecoveredReportBytes(input,dep){
"use strict";
const I=dep.identity,codec=dep.codec,parse=dep.parse,utf8=dep.utf8;
const identity=x=>typeof x==="string"?I.identity(x):{bytes:x.length,sha256:I.digest(x)};
const checks=[];function ck(ok,label){if(!ok)throw Error("native3439 root receipt: "+label);checks.push({label,pass:true});}
function same(a,b,label){ck(a.bytes===b.bytes&&a.sha256===b.sha256,label);}
function parsed(raw,label){const p=parse(raw);ck(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,label+" strict whole JSON");return p;}
const run=parsed(input.run_raw,"official receiver run").value,jobs=parsed(input.jobs_raw,"official receiver jobs").value,artifacts=parsed(input.artifacts_raw,"official receiver artifacts").value;
ck(run.id===50441851755&&run.head_sha==="88cc895fcf260e4442b5120eff8f85d14e390125"&&run.run_attempt===1&&run.workflow_id===460022319&&run.event==="push"&&run.path===".github/workflows/hia-retained3439-native-archive-recovery.yml"&&run.status==="completed"&&run.conclusion==="success","exact successful receiver run identity");
const job=jobs.jobs.find(j=>j.id===155639776402);ck(job&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="success","exact successful original attempt job");
for(const n of [1,2,3,4,5,6,12,13]){const s=job.steps.find(x=>x.number===n);ck(s&&s.status==="completed"&&s.conclusion==="success","actual receiver step "+n);}
const reader=dep.makeChunkReader(identity,codec,parse,null),records=reader.records(input.log_raw);
const unique=status=>{const a=records.filter(x=>x.value.status===status);ck(a.length===1,"one complete "+status);return a[0].value;};
const source=unique("PASS_COMPLETE_FIXED_NATIVE_ARCHIVE_RECOVERY_SOURCE_ONLY"),result=unique("PASS_COMPLETE_NATIVE3439_ORIGINAL_ARCHIVE_REPORT_BYTES_ONLY"),upload=unique("COMPLETE_RETAINED3439_ARCHIVE_RECOVERY_UPLOAD_FINALIZED");
ck(records.length===204&&records.filter(x=>x.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK").length===200,"complete actual record census");
ck(result.current_run===run.id&&result.current_run_attempt===1&&result.current_head===run.head_sha,"actual result receiver binding");
ck(result.original_run===50426987819&&result.original_job===155590871709&&result.original_head==="7be375092cf40d955485feec123b11cd28fb4f3f"&&result.original_attempt===1&&result.original_artifact===17289162889,"unchanged failed original native run selection");
ck(result.native_executed===false&&result.Torch_executed===false&&result.archived_code_executed===false&&result.original_qualifiers_reexecuted===false&&result.native_qualification_recomputed===false&&result.runtime_qualified===false&&result.original_report_bytes_changed===false&&result.original_report_bytes_truncated===false&&result.full_pytorch_rewrite_complete===false,"actual receiver preserved read-only qualification boundary");
ck(result.qualification==="HOLD"&&upload.qualification==="HOLD"&&upload.receive_step_outcome==="success","original acceptance remains HOLD");
const ar=artifacts.artifacts.find(a=>a.id===17293432070);ck(ar&&ar.name==="retained3439-native-recovery-50441851755-1"&&ar.size_in_bytes===1788978&&ar.digest==="sha256:ac3adafc4c697e2ad5ff2a5663da2822251eb446099cb77a020286c5a33f8ee4"&&ar.expired===false&&ar.workflow_run.id===run.id&&ar.workflow_run.head_sha===run.head_sha,"actual final recovery artifact exact identity");
ck(upload.complete_artifact.id===ar.id&&upload.complete_artifact.digest===ar.digest&&upload.complete_artifact.size_in_bytes===ar.size_in_bytes,"upload and official artifact binding");
const chunks=records.filter(x=>x.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"),sum=chunks.reduce((a,x)=>a+x.value.encoded.length,0);
ck(sum===2378352&&sum===result.complete_export.encoded_characters&&sum<=4194304,"unchanged global4MiB encoded cap");
const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304},invName="retained3439-native-archive-recovery/export-inventory.json";
const decInv=reader.decodeChunks(records,invName,"retained3439-native-complete-export-inventory",result.complete_export.inventory,format),inventoryRaw=utf8.decode(decInv.bytes);
same(identity(inventoryRaw),result.complete_export.inventory,"complete inventory exact UTF8 bytes");
const inv=parsed(inventoryRaw,"complete inventory").value;
ck(inv.file_count===58&&inv.files.length===58&&inv.complete_bytes===16191694&&inv.maximum_part_bytes===900000&&inv.original_chunk_characters===16384&&inv.original_encoded_cap===4194304&&inv.original_stream_cap===1048576,"unchanged original part and stream limits");
ck(inv.original_run===result.original_run&&inv.original_job===result.original_job&&inv.original_head===result.original_head&&inv.original_artifact===result.original_artifact&&inv.original_attempt===1,"inventory original failed run binding");
same(inv.whole_original_ZIP,result.whole_original_ZIP,"inventory original ZIP identity");
ck(inv.selected_original_members.length===44&&new Set(inv.selected_original_members).size===44,"exact44 selected original report members");
const rawFiles={},fileProofs=[],partProofs=[decInv.proof],used=new Set([invName]);let total=0,totalParts=0;
for(let i=0;i<inv.files.length;i++){
 const f=inv.files[i];ck(f.ordinal===i&&typeof f.path==="string"&&f.path.length>0&&!f.path.startsWith("/")&&!f.path.split("/").some(x=>x==="."||x===".."||x==="")&&!Object.hasOwn(rawFiles,f.path),"unique original relative file path "+i);
 ck(f.entire_original_byte_range_covered_once===true&&f.part_count===f.parts.length&&f.parts.length>=1&&Number.isSafeInteger(f.identity.bytes)&&f.identity.bytes>=0&&f.identity.bytes<=16777216,"whole file bounded directory "+i);
 const bytes=new Uint8Array(f.identity.bytes);let at=0;
 for(let j=0;j<f.parts.length;j++){
  const p=f.parts[j];ck(p.index===j&&p.start===at&&p.end-p.start===p.identity.bytes&&p.end<=bytes.length&&p.identity.bytes<=900000&&!used.has(p.member),"complete contiguous original range "+i+":"+j);used.add(p.member);
  const d=reader.decodeChunks(records,p.member,"retained3439-native-complete-report-part",p.identity,format);
  ck(d.chunks.length===p.chunk_count,"original chunk count "+i+":"+j);same(d.proof.compressed_identity,p.compressed_identity,"original complete compressed pin "+i+":"+j);
  ck(d.chunks.reduce((s,x)=>s+x.value.encoded.length,0)===p.encoded_characters,"full encoded range "+i+":"+j);
  bytes.set(d.bytes,at);at=p.end;partProofs.push(d.proof);totalParts++;
 }
 ck(at===bytes.length,"entire original byte range covered once "+i);same(identity(bytes),f.identity,"complete reassembled original file SHA256 "+i);
 const raw=utf8.decode(bytes);same(identity(raw),f.identity,"whole UTF8 roundtrip "+i);let stats=null;if(f.path.endsWith(".json"))stats=parsed(raw,"file "+i).stats;
 rawFiles[f.path]=raw;fileProofs.push({path:f.path,identity:f.identity,part_count:f.part_count,whole_UTF8_and_SHA256_verified:true,strict_JSON:stats,original_physical:f.physical});total+=bytes.length;
}
ck(total===inv.complete_bytes&&total===result.complete_export.complete_bytes&&totalParts===73&&totalParts===result.complete_export.part_count,"complete58-file73-part byte census");
ck(used.size===74&&new Set(chunks.map(x=>x.value.original_member)).size===74&&chunks.every(x=>used.has(x.value.original_member)),"all200 chunk records used exactly once");
ck(inv.selected_original_members.every(p=>Object.hasOwn(rawFiles,"selected/"+p)),"every44 selected original report received whole");
return {report:{schema:"heptatorch.retained3439.actual-root-complete-report-receipt.v1",status:"PASS_COMPLETE_ORIGINAL_REPORT_BYTES_RECEIVED_ONLY",run:run.id,job:job.id,head:run.head_sha,attempt:1,original_run:result.original_run,original_job:result.original_job,original_head:result.original_head,original_attempt:1,original_artifact:result.original_artifact,complete_actual_inputs:Object.fromEntries(Object.entries(input).map(([k,v])=>[k,identity(v)])),complete_inventory:identity(inventoryRaw),complete_original_export_file_count:58,complete_original_selected_file_count:44,complete_original_export_bytes:total,chunk_count:200,part_count:totalParts,encoded_characters:sum,check_count:checks.length,complete_checks:checks,complete_file_proofs:fileProofs,complete_part_proofs:partProofs,producer_reported_whole_original_ZIP:result.whole_original_ZIP,producer_reported_whole_original_TAR:result.whole_original_TAR,whole_original_ZIP_or_TAR_received_in_this_host:false,original_failed_run_reclassified:false,original_native_qualification_recomputed_in_this_host:false,native_executed:false,Torch_executed:false,qualification:"HOLD"},rawFiles,inventoryRaw};
}
