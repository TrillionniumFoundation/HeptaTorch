function createSaved6ManifestTransport(identity, originalChunkReader, strictJSON, strictUTF8, fixedProfile) {
 "use strict";
 const P=fixedProfile,need=(v,m)=>{if(!v)throw Error("Saved6 manifest transport: "+m);};
 const object=v=>v!==null&&typeof v==="object"&&!Array.isArray(v);
 const keys=(v,expected)=>object(v)&&Object.keys(v).sort().join("\0")===expected.slice().sort().join("\0");
 const eq=(a,b)=>{if(a===b)return true;if(typeof a!==typeof b||a===null||b===null)return false;
  if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>eq(v,b[i]));
  if(typeof a==="object")return keys(a,Object.keys(b))&&Object.keys(a).every(k=>eq(a[k],b[k]));return false;};
 const pin=(value,max=8589934592)=>{need(keys(value,["bytes","sha256"])&&Number.isSafeInteger(value.bytes)&&value.bytes>=0&&value.bytes<=max&&/^[0-9a-f]{64}$/.test(value.sha256),"whole bytes/SHA256 identity");return value;};
 const parse=raw=>{const got=strictJSON(typeof raw==="string"?raw:strictUTF8.decode(raw));need(got.stats.complete_parse&&got.stats.duplicate_keys_rejected&&got.stats.exact_nonfinite_number_tokens===0,"whole lossless JSON with no duplicate keys or nonfinite numbers");return got;};
 let admitted=null;
 function admitSources(files){
  need(object(files),"complete source files");const expected=[...P.source_files,...P.primitives];
  need(keys(files,expected.map(r=>r.path)),"all fixed producer and unchanged primitive sources exactly once");
  const rows=[];for(const row of expected){need(typeof files[row.path]==="string"&&eq(identity(files[row.path]),{bytes:row.bytes,sha256:row.sha256}),"whole fixed source "+row.path);rows.push({path:row.path,identity:{bytes:row.bytes,sha256:row.sha256}});}
  const C=parse(files[P.namespace+"source-contract.json"]).value,L=parse(files[P.namespace+"source-lock.json"]).value;
  const W=parse(files[P.receiving.workflow]).value;
  need(eq(identity(files[P.namespace+"source-contract.json"]),P.contract)&&eq(identity(files[P.namespace+"source-lock.json"]),P.source_lock),"complete contract and whole lock pins");
  need(C.run_id===50449630902&&C.job_id===155664561455&&C.artifact_id===17296064646&&C.run_head==="7dfa15c1b3d11448c3221cfacfe5c265e054f6a1","exact original successful application source binding");
  need(C.mode==="COMPLETE_MANIFEST_AND_SELECTION_ONLY"&&C.original_file_count===63024&&C.original_file_bytes===3243132332,"explicit complete first-manifest scope");
  need(C.limits.maximum_encoded_characters===33554432&&C.limits.maximum_part_bytes===900000&&C.limits.maximum_original_stream_bytes===1048576&&C.limits.chunk_characters===16384,"all unchanged complete original byte transport bounds");
  need(C.limits.maximum_selected_file_count===2048&&C.limits.maximum_original_member_bytes===67108864&&C.limits.maximum_selected_original_bytes===268435456,"original selection bounds remain observations");
  need(Object.keys(L.files).length===30&&W.jobs.receive.steps.length===5,"whole original receiving lock and five-step workflow");
  for(const [path,value]of Object.entries(L.files))need(eq(value,identity(files[path])),"all source-lock inputs whole-bound "+path);
  admitted={contract:C,lock:L,workflow:W,source_receipt:{schema:"heptatorch.saved6.manifest-host-source-admission.v1",status:"PASS_FIXED_SOURCE_ONLY",
    complete_inputs:rows,source_lock:P.source_lock,producer_workflow:identity(files[P.receiving.workflow]),
    fixed_receiving:P.receiving,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}};
  return admitted.source_receipt;
 }
 function receivingMetadata(official){
  need(keys(official,["run","jobs","artifacts","log"]),"one complete receiving official input set");
  const parsed={};for(const role of ["run","jobs","artifacts","log"]){const row=official[role];need(typeof row.raw==="string"&&eq(identity(row.raw),pin(row.identity)),"whole captured receiving "+role);if(role!=="log")parsed[role]=parse(row.raw).value;}
  const r=parsed.run,j=parsed.jobs,a=parsed.artifacts,F=P.receiving;
  need(r.id===F.run_id&&r.head_sha===F.head&&r.run_attempt===1&&r.workflow_id===F.workflow_id&&r.path===F.workflow&&r.head_branch===F.branch&&r.event==="push","exact receiving run identity");
  need(r.status==="completed"&&r.conclusion==="success"&&r.repository.id===F.repository_id&&r.head_repository.id===F.repository_id&&r.repository.full_name===F.repository&&r.head_repository.full_name===F.repository,"official receiving terminal success and repository");
  need(j.total_count===1&&j.jobs.length===1,"entire receiving single-job page");
  const job=j.jobs[0];need(job.id===F.job_id&&job.run_id===F.run_id&&job.head_sha===F.head&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="success","exact receiving terminal job");
  const names=["Set up job",...admitted.workflow.jobs.receive.steps.map(s=>s.name),"Post "+admitted.workflow.jobs.receive.steps[0].name,"Complete job"];
  need(eq(job.steps.map(s=>s.name),names),"all required official receiving steps including final post steps");
  let prior=0;for(const step of job.steps){need(Number.isSafeInteger(step.number)&&step.number>prior&&step.status==="completed"&&step.conclusion==="success","every required official step successful with its original ordinal");prior=step.number;}
  need(a.total_count===1&&a.artifacts.length===1,"entire receiving artifact page");
  const artifact=a.artifacts[0];need(Number.isSafeInteger(artifact.id)&&artifact.id>0&&artifact.expired===false&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"actual complete receiving artifact metadata");
  need(artifact.workflow_run.id===F.run_id&&artifact.workflow_run.head_sha===F.head&&artifact.workflow_run.repository_id===F.repository_id,"receiving artifact is from exact terminal run");
  need(artifact.name==="hia-saved6-native22-manifest-receive-"+F.run_id+"-"+F.attempt,"exact current artifact name from fixed workflow");
  return {run:r,job,artifact,official_identities:Object.fromEntries(Object.entries(official).map(([k,v])=>[k,v.identity]))};
 }
 async function receive(official,persistPart,auditMetadata,checkpoint){
  need(admitted!==null,"fixed source admission precedes all actual receiving");
  need(typeof persistPart==="function"&&typeof auditMetadata==="function","explicit immutable whole-part persistence and complete metadata audit callbacks");
  const meta=receivingMetadata(official),C=admitted.contract,limits=C.limits;
  const rows=originalChunkReader.records(official.log.raw);
  const artifactRows=rows.filter(row=>row.value.status==="SAVED6_NATIVE22_MANIFEST_RECEIPT_ARTIFACT");
  need(artifactRows.length===1&&keys(artifactRows[0].value,["status","artifact_id","sha256"])&&artifactRows[0].value.artifact_id===meta.artifact.id&&"sha256:"+artifactRows[0].value.sha256===meta.artifact.digest,"whole actual upload receipt equals complete official artifact");
  const end=rows.filter(r=>r.value.status==="PASS_COMPLETE_ORIGINAL_SAVED6_NATIVE22_MANIFEST_BYTES_ONLY");
  const errors=rows.filter(r=>r.value.status==="FAIL_COMPLETE_ORIGINAL_SAVED6_NATIVE22_MANIFEST_RECEIPT");
  need(end.length===1&&errors.length===0,"one complete successful manifest receipt result and no discarded failure");
  const result=end[0].value;
  need(result.schema==="heptatorch.saved6-native22.application-manifest-receive.result.v1"&&result.original_run===C.run_id&&result.original_job===C.job_id&&result.original_head===C.run_head&&result.original_artifact===C.artifact_id,"whole producer result original run binding");
  for(const flag of ["native_executed","Torch_executed","compiler_executed","archived_code_executed","original_failure_reclassified","original_qualification_recomputed","application_report_body_received","original_XZ_decoded","actual_native_ELF_bytes_exported"])need(result[flag]===false,"original scope flag "+flag);
  need(result.qualification==="HOLD"&&eq(result.whole_original_ZIP,C.zip)&&eq(result.whole_original_XZ,C.archive)&&eq(result.whole_original_manifest,C.manifest),"first-stage result retains archive/source and HOLD scope");
  need(result.complete_original_manifest_members===C.original_file_count&&result.complete_original_manifest_file_bytes===C.original_file_bytes,"complete original manifest census");
  for(const row of rows)if(Object.prototype.hasOwnProperty.call(row.value,"encoded")||Object.prototype.hasOwnProperty.call(row.value,"original_member"))need(row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&typeof row.value.original_member==="string"&&row.value.original_member.startsWith(P.prefix),"no malformed or undeclared encoded record is filtered away");
  const chunks=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
  need(chunks.length>0,"original complete metadata chunks exist");
  for(const row of chunks)need(typeof row.value.original_member==="string"&&row.value.original_member.startsWith(P.prefix),"no unknown original chunk source");
  const globalEncoded=chunks.reduce((n,r)=>n+r.value.encoded.length,0);
  need(globalEncoded<=limits.maximum_encoded_characters&&globalEncoded===result.complete_export.encoded_characters,"all complete encoded metadata within unchanged global bound");
  const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:P.strict_original_stream_encoded_bound};
  const inventoryMember=P.prefix+"export-inventory.json",inventoryPin=pin(result.complete_export.inventory,limits.maximum_part_bytes);
  const decoded=originalChunkReader.decodeChunks(rows,inventoryMember,"saved6-native22-manifest-complete-export-inventory",inventoryPin,format);
  const inventory=parse(decoded.bytes).value;
  need(inventory.schema==="heptatorch.saved6-native22.application-manifest-receive.complete-export.v1"&&inventory.status==="COMPLETE_SAVED6_NATIVE22_MANIFEST_SELECTION_BYTE_EXPORT_PLAN","complete original export inventory schema/status");
  need(inventory.original_run===C.run_id&&inventory.original_job===C.job_id&&inventory.original_head===C.run_head&&inventory.original_attempt===1&&inventory.original_artifact===C.artifact_id,"original export inventory binding");
  need(eq(inventory.whole_original_ZIP,C.zip)&&eq(inventory.whole_original_manifest,C.manifest)&&eq(inventory.whole_original_XZ,C.archive)&&eq(inventory.limits,limits),"all fixed archive identities and transport limits");
  need(inventory.file_count===17&&Array.isArray(inventory.files)&&inventory.files.length===17&&eq(inventory.files.map(r=>r.path),P.expected_metadata_paths),"all seventeen original metadata files in exact producer order");
  for(const flag of ["application_report_body_received","original_XZ_decoded","original_reports_truncated","original_bytes_changed","compiler_executed","native_executed","Torch_executed","archived_code_executed"])need(inventory[flag]===false,"complete export scope "+flag);
  need(inventory.qualification==="HOLD"&&inventory.original_archive_member_count===C.original_file_count,"whole manifest inventory scope");
  const wanted=[inventoryMember],receipts=[],documents=Object.create(null);let bytes=0,partCount=0,observedChunks=decoded.chunks.length,observedEncoded=decoded.chunks.reduce((n,r)=>n+r.value.encoded.length,0);
  const savedInventory=await persistPart({file:"export-inventory.json",ordinal:-1,index:0,start:0,end:decoded.bytes.length,identity:inventoryPin},decoded.bytes);
  need(savedInventory&&eq(savedInventory.identity,inventoryPin)&&savedInventory.whole_remote_readback_equal===true,"complete export inventory immutable byte readback");
  for(let ordinal=0;ordinal<inventory.files.length;ordinal++){
   const file=inventory.files[ordinal],expectedName=P.expected_metadata_paths[ordinal];
   need(keys(file,["ordinal","path","identity","physical","part_count","parts","complete_original_bytes_preserved","byte_encoding"])&&file.ordinal===ordinal&&file.path===expectedName&&file.byte_encoding==="raw"&&file.complete_original_bytes_preserved===true,"exact complete original file metadata row");
   pin(file.identity,C.manifest.bytes+65536);
   need(keys(file.physical,["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"])&&Object.values(file.physical).every(v=>typeof v==="string"&&/^(0|[1-9][0-9]*)$/.test(v))&&BigInt(file.physical.st_size)===BigInt(file.identity.bytes)&&BigInt(file.physical.st_nlink)===1n&&(BigInt(file.physical.st_mode)&61440n)===32768n,"all seven complete transport physical fields");
   need(file.part_count===file.parts.length&&file.part_count===Math.ceil(Math.max(1,file.identity.bytes)/limits.maximum_part_bytes),"complete file part census");
   const whole=new Uint8Array(file.identity.bytes),stored=[];let at=0;
   for(let index=0;index<file.parts.length;index++){
    const part=file.parts[index],member=P.prefix+"files/"+String(ordinal).padStart(4,"0")+"/part-"+String(index).padStart(4,"0")+".bin";
    need(keys(part,["index","start","end","member","identity","compressed_identity","chunk_count","encoded_characters"])&&part.index===index&&part.start===at&&part.member===member,"exact complete part fields/order/name");
    pin(part.identity,limits.maximum_part_bytes);pin(part.compressed_identity,P.strict_original_stream_encoded_bound);
    need(part.identity.bytes===Math.min(limits.maximum_part_bytes,file.identity.bytes-at)&&part.end===at+part.identity.bytes,"every original byte in one complete contiguous part");
    wanted.push(member);
    const got=originalChunkReader.decodeChunks(rows,member,"saved6-native22-manifest-complete-byte-part",part.identity,format);
    need(got.chunks.length===part.chunk_count&&eq(got.proof.compressed_identity,part.compressed_identity)&&got.chunks.reduce((n,r)=>n+r.value.encoded.length,0)===part.encoded_characters,"entire original compressed part metadata");
    whole.set(got.bytes,at);at=part.end;observedChunks+=got.chunks.length;observedEncoded+=part.encoded_characters;partCount++;
    const storedPart=await persistPart({file:file.path,ordinal,index,start:part.start,end:part.end,identity:part.identity},got.bytes);
    need(storedPart&&eq(storedPart.identity,part.identity)&&storedPart.whole_remote_readback_equal===true,"every decoded original part saved and fully reread");
    stored.push({index,start:part.start,end:part.end,identity:part.identity,original_member:member,complete_transport_proof:got.proof,persistence:storedPart});
    if(checkpoint)await checkpoint({status:"COMPLETE_ORIGINAL_METADATA_PART_PERSISTED",ordinal,index,file:file.path,identity:part.identity,persistence:storedPart});
   }
   need(at===file.identity.bytes&&eq(identity(whole),file.identity),"complete reconstructed original file SHA256 and byte extent");
   const parsed=parse(whole);documents[file.path]={value:parsed.value,identity:file.identity,parse_statistics:parsed.stats};
   receipts.push({ordinal,path:file.path,identity:file.identity,parts:stored,original_transport_physical:file.physical,complete_lossless_JSON:parsed.stats});
   bytes+=file.identity.bytes;
   if(checkpoint)await checkpoint({status:"COMPLETE_ORIGINAL_METADATA_FILE_RECEIVED",ordinal,path:file.path,identity:file.identity,part_count:stored.length});
  }
  need(new Set(wanted).size===wanted.length&&chunks.length===observedChunks&&eq([...new Set(chunks.map(r=>r.value.original_member))],wanted),"all original chunks consumed in exact file/part order without extras");
  need(globalEncoded===observedEncoded&&bytes===inventory.complete_bytes&&bytes===result.complete_export.complete_bytes&&bytes+inventoryPin.bytes<=limits.maximum_total_export_bytes,"entire original raw and encoded global extents");
  need(result.complete_export.complete_files===17&&result.complete_export.complete_parts===partCount,"original final complete export counts");
  const semantic=auditMetadata(documents,C,admitted.lock,admitted.source_receipt,meta,result,inventory);
  return {schema:"heptatorch.saved6-native22.manifest-strict-host-receipt.v1",status:"PASS_COMPLETE_ACTUAL_MANIFEST_METADATA_ONLY",
   complete_source_admission:admitted.source_receipt,complete_receiving_official:meta,
   complete_inventory_identity:inventoryPin,inventory_persistence:savedInventory,
   files:receipts,file_count:receipts.length,complete_original_bytes:bytes,original_chunk_count:chunks.length,
   original_encoded_characters:observedEncoded,complete_part_count:partCount,
   complete_original_producer_result:result,complete_metadata_audit:semantic,
   current_actual_native_images_requalified:false,original_application_report_bodies_received:false,
   original_XZ_decoded:false,original_application_repeated:false,original_qualification_recomputed:false,
   native_executed:false,Torch_executed:false,qualification:"HOLD"};
 }
 return Object.freeze({admitSources,receive});
}
