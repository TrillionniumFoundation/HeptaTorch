function createMain3908Fixed1071WindowReceiver(U,UTF8,parseJSON,codec,transport,Plan,streamSHA){
"use strict";
const jobsByWindow=[155998393412,155998393432,155998393565,155998393466,155998393560,155998393434,155998393410,155998393384,155998393470,155998393490,155998393416,155998393446,155998394797,155998395309,155998394994,155998394974];
const eq=Plan.equal;
function base64(bytes){const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",blocks=[];let block="";for(let i=0;i<bytes.length;i+=3){const x=bytes[i],b=i+1<bytes.length,c=i+2<bytes.length,y=b?bytes[i+1]:0,z=c?bytes[i+2]:0;block+=alphabet[x>>>2]+alphabet[((x&3)<<4)|(y>>>4)]+(b?alphabet[((y&15)<<2)|(z>>>6)]:"=")+(c?alphabet[z&63]:"=");if(block.length>=16384){blocks.push(block);block="";}}if(block)blocks.push(block);return blocks.join("");}
async function receiveWindow(token,input,io){
 const d=Plan.data(token),checks=[];const need=(v,n)=>{if(!v)throw Error("fixed1071 actual window "+input.window+": "+n);checks.push(n);};
 need(Number.isSafeInteger(input.window)&&input.window>=0&&input.window<16,"fixed window ordinal");const n=input.window,pw=d.plan.complete_windows[n],cw=d.collection.complete_windows[n];
 for(const[k,raw]of Object.entries(input.complete_originals))need(eq(U.identity(raw),input.complete_identities[k]),"whole official original "+k);
 const run=parseJSON(input.complete_originals.run).value,jobs=parseJSON(input.complete_originals.jobs).value,artifacts=parseJSON(input.complete_originals.artifacts).value,log=input.complete_originals.log;
 need(run.id===50555634386&&run.run_attempt===1&&run.head_sha==="a7453c6b8938297a9565c2a8e888c967635c18e2"&&run.workflow_id===460868530&&run.path===".github/workflows/hia-main3908-original48-streaming-receive.yml"&&run.event==="push"&&["queued","in_progress","completed"].includes(run.status),"whole original receiver identity while other windows may be pending");
 need(jobs.total_count===jobs.jobs.length&&jobs.jobs.length===17,"complete actual jobs page");const same=jobs.jobs.filter(j=>j.id===jobsByWindow[n]);need(same.length===1,"unique fixed selected actual job");const job=same[0];
 need(job.name==="deliver ("+n+")"&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="success","entire exact terminal delivery job");
 const stepNames=["Set up job","Checkout exact complete fixed1071 streaming receiver","Admit all complete source files and exact CPython before any original bytes","Check the same complete fixed source and original selection","Download exactly the prepared artifact ID from this run","Validate all handoff bytes and emit this full bounded original window","Retain complete failure metadata without repeating successful original windows","Always preserve complete delivery and failure evidence","Post Checkout exact complete fixed1071 streaming receiver","Complete job"];
 need(eq(job.steps.map(s=>s.name),stepNames)&&job.steps.every((s,i)=>s.status==="completed"&&s.conclusion===(i===6?"skipped":"success")&&Number.isSafeInteger(s.number)&&(i===0||s.number>job.steps[i-1].number)),"all actual source-owned steps and sole unused failure export");
 need(artifacts.total_count===artifacts.artifacts.length&&artifacts.total_count<=100,"whole current artifact page");
 const found=artifacts.artifacts.filter(a=>a.id===17337107491);need(found.length===1,"one complete exact same-run handoff artifact");const artifact=found[0];
 need(artifact.name==="hia-main3908-original48-streaming-handoff-50555634386-1"&&artifact.size_in_bytes===65963053&&artifact.digest==="sha256:1dc5839833c3fee702d9cc6373f7bf1c3faa74d0a707fc559cfd34e81c6c7bb7"&&artifact.expired===false&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"all actual handoff identity fields");
 const all=transport.records(log),binary=all.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"),ends=all.filter(r=>r.value.schema==="heptatorch.main3908.original48.complete-streaming-delivery-EOF.v1"),preparedEnds=all.filter(r=>r.value.schema==="heptatorch.main3908.original48.prepared-window-EOF.v1");
 need(ends.length===1&&preparedEnds.length===1,"one full delivery EOF and one complete prepared EOF");const end=ends[0].value;
 need(end.status==="COMPLETE_FIXED1071_ORIGINAL_WINDOW_BYTES_DELIVERED"&&end.window===n&&end.windows===16&&eq(end.complete_data_plan,d.pins.plan)&&eq(end.complete_window_collection,d.pins.collection)&&eq(end.complete_prepared_log,cw.complete_log)&&eq(end.complete_window_index,cw.complete_index),"all entire actual delivery EOF identities");
 need(end.original_failure_reclassified===false&&end.original16MiB_global_predicate_passed===false&&end.whole_original_file_completion_requires_all_parts===true&&end.archived_code_executed===false&&end.native_reexecuted===false&&end.full_native_or_application_qualification===false,"all actual transport-only scope retained");
 const indexName="recovery/window-"+String(n).padStart(4,"0")+"/complete-index.json",proofName="recovery/window-"+String(n).padStart(4,"0")+"/complete-delivery.json";
 const parts=pw.complete_part_ordinals.map(o=>d.plan.complete_parts[o]),allowed=[proofName,indexName,...parts.map(p=>p.member)];
 need(new Set(allowed).size===parts.length+2&&binary.every(r=>allowed.includes(r.value.original_member))&&new Set(binary.map(r=>r.value.original_member)).size===allowed.length,"all and only exact declared complete streams");
 need(all.every(r=>!(Object.hasOwn(r.value,"encoded")||Object.hasOwn(r.value,"original_member"))||r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&allowed.includes(r.value.original_member)),"no malformed binary record silently ignored");
 const fmt={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
 need(end.complete_delivery_proof.bytes<=675000&&cw.complete_index.bytes<=675000,"both metadata streams fit fixed raw part budget");
 const pd=transport.decodeChunks(all,proofName,"complete-main3908-streaming-delivery-proof",end.complete_delivery_proof,fmt);
 const id=transport.decodeChunks(all,indexName,"complete-main3908-streaming-window-index",cw.complete_index,fmt);
 const proofRaw=UTF8.decode(pd.bytes),indexRaw=UTF8.decode(id.bytes),proof=parseJSON(proofRaw).value,index=parseJSON(indexRaw).value;
 need(eq(U.identity(proofRaw),end.complete_delivery_proof)&&eq(U.identity(indexRaw),cw.complete_index),"complete unaltered metadata byte identities");
 const fileRows=pw.file_ordinals.map(o=>Object.fromEntries(Object.entries(d.plan.complete_files[o]).filter(([k])=>k!=="complete_parts")));
 need(index.schema==="heptatorch.main3908.original48.complete-streaming-window-index.v1"&&index.profile===d.contract.schema&&index.window===n&&index.window_count===16&&eq(index.whole_data_plan,d.pins.plan)&&eq(index.original_ZIP,d.contract.zip)&&eq(index.original_manifest,d.pins.manifest)&&index.original_artifact_id===17332949059&&eq(index.complete_window,pw)&&eq(index.complete_parts,parts)&&eq(index.complete_files,fileRows),"entire decoded index equals exact full plan projection");
 need(index.original16MiB_global_predicate_passed===false&&index.whole_file_completion_must_be_joined_across_all_declared_parts===true&&index.original_failure_reclassified===false&&index.every_part_is_arbitrary_bytes===true&&index.runtime_or_application_qualified===false,"complete index original scope");
 need(proof.schema==="heptatorch.main3908.original48.complete-streaming-delivery-proof.v1"&&proof.window===n&&eq(proof.complete_source_lock,d.pins.source_lock)&&eq(proof.complete_handoff_manifest,d.pins.handoff)&&eq(proof.complete_data_plan,d.pins.plan)&&eq(proof.complete_window_collection,d.pins.collection)&&eq(proof.complete_window_index,cw.complete_index),"all entire actual delivery proof associations");
 need(eq(proof.complete_sources_before,proof.complete_sources_after)&&eq(Object.keys(proof.complete_sources_before).sort(),Object.keys(d.lock.files).sort()),"whole actual source population unchanged");
 function integer(v){return Number.isSafeInteger(v)||v&&eq(Object.keys(v),["exact_integer"])&&/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer);}
 function physical(v,bytes,label){need(v&&eq(Object.keys(v).sort(),["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"])&&Object.values(v).every(integer)&&v.st_size===bytes&&v.st_nlink===1&&(v.st_mode&61440)===32768,"all seven exact physical fields "+label);}
 for(const[name,pin]of Object.entries(d.lock.files)){const r=proof.complete_sources_before[name];need(eq(r.identity,pin),"whole actual source identity "+name);physical(r.physical,pin.bytes,"source "+name);}
 for(const label of ["complete_actual_before_official","complete_actual_after_official"]){
  const o=proof[label],r=o.complete_run,a=o.complete_artifacts;
  need(r.id===run.id&&r.run_attempt===1&&r.head_sha===run.head_sha&&r.path===run.path&&r.event==="push"&&r.head_branch==="hia/continuation-20261215","complete "+label+" original run");
  need(a.total_count===a.artifacts.length&&a.total_count<=100,"complete "+label+" artifact population");
  const wanted=a.artifacts.filter(x=>x.id===artifact.id);need(wanted.length===1&&eq(wanted[0],artifact),"whole same original handoff artifact "+label);
  const fields=["id","run_attempt","head_sha","path","event","head_branch"];need(eq(o.fixed_binding,{run:Object.fromEntries(fields.map(k=>[k,r[k]])),complete_artifact:artifact}),"exact original fixed official projection "+label);
 }
 need(eq(proof.complete_actual_before_official.fixed_binding,proof.complete_actual_after_official.fixed_binding),"all fixed original before/after metadata same");
 need(proof.complete_handoff_readbacks.length===d.handoff.complete_files.length,"all51 whole same-run handoff readbacks");
 for(let i=0;i<d.handoff.complete_files.length;i++){const e=d.handoff.complete_files[i],r=proof.complete_handoff_readbacks[i];need(r.path===e.path&&eq(r.identity,e.identity),"whole actual handoff original "+e.path);physical(r.physical,e.identity.bytes,"handoff "+e.path);}
 const observedLog=proof.complete_window_log;need(eq(observedLog.complete_log,cw.complete_log)&&observedLog.complete_chunk_count===cw.complete_EOF.complete_chunk_count&&observedLog.complete_encoded_characters===cw.complete_EOF.complete_encoded_characters&&observedLog.complete_raw_part_bytes===pw.raw_part_bytes&&observedLog.all_arbitrary_part_bytes_independently_decoded===true,"complete prepared log validation from actual producer");physical(observedLog.physical,cw.complete_log.bytes,"prepared full log");
 need(proof.every_arbitrary_part_independently_decoded===true&&proof.original_failure_reclassified===false&&proof.original16MiB_global_predicate_passed===false&&proof.original_ZIP_or_TAR_redecoded===false&&proof.whole_original_file_completion_requires_all_parts===true&&proof.actual_native_or_application_qualified===false,"all actual producer byte custody boundaries");
 const proofEncoded=pd.chunks.reduce((s,r)=>s+r.value.encoded.length,0),indexEncoded=id.chunks.reduce((s,r)=>s+r.value.encoded.length,0),dataEncoded=parts.reduce((s,p)=>s+p.encoded_characters,0);
 const rawTotal=pw.raw_part_bytes+pd.bytes.length+id.bytes.length,referenceTotal=pw.complete_file_bytes_referenced+pd.bytes.length+id.bytes.length;
 need(proofEncoded<=524288&&indexEncoded<=524288&&dataEncoded<=3145728&&proofEncoded+indexEncoded+dataEncoded<=4194304&&rawTotal<=67108864&&referenceTotal<=67108864&&fileRows.length+2<=256,"every actual metadata/index/data byte in unchanged original window caps");
 need(eq(preparedEnds[0].value,cw.complete_EOF)&&end.complete_encoded_characters_including_all_indices_and_proof===proofEncoded+indexEncoded+dataEncoded&&end.complete_chunk_count===binary.length&&end.complete_raw_part_bytes===pw.raw_part_bytes&&end.complete_raw_bytes_including_index_and_proof===rawTotal&&end.complete_whole_file_reference_bytes_including_index_and_proof===referenceTotal&&end.complete_files_including_index_and_proof===fileRows.length+2,"all exact actual EOF counts");
 const lines=log.split("\n"),strip=s=>s.replace(/^\uFEFF(?=[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z )/,"").replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /,"");
 const firstIndex=id.chunks[0].line,last=preparedEnds[0].line,rawLines=[];
 for(let line=firstIndex;line<=last;line++){const raw=strip(lines[line-1]);need(raw.startsWith("{")&&!raw.includes("\ufeff"),"unmodified whole prepared JSON line "+line);parseJSON(raw);rawLines.push(raw+"\n");}
 const preparedRaw=rawLines.join("");need(eq(U.identity(preparedRaw),cw.complete_log),"whole prepared log SHA and exact EOF bytes from full Actions log");
 const order=binary.map(r=>r.value.original_member).filter((name,i,a)=>i===0||a[i-1]!==name);need(eq(order,allowed),"whole metadata and data stream order");
 const proofPin=await io.publish(proofRaw,"window-"+n+"/complete-delivery.json"),indexPin=await io.publish(indexRaw,"window-"+n+"/complete-index.json");
 const received=[];
 for(const p of parts){
  const got=transport.decodeChunks(all,p.member,p.role,p.raw_identity,fmt);
  need(eq(got.proof.compressed_identity,p.compressed_identity)&&got.chunks.length===p.chunk_count&&got.chunks.reduce((s,r)=>s+r.value.encoded.length,0)===p.encoded_characters,"complete declared compressed/raw stream "+p.ordinal);
  const encoded=base64(got.bytes);need(encoded.length<=900000&&eq(U.identity(codec.decodeBase64(encoded)),p.raw_identity),"canonical whole raw arbitrary-byte part "+p.ordinal);
  const rawIdentity=U.identity(encoded),saved=await io.publish(encoded,"raw-parts/"+String(p.ordinal).padStart(4,"0")+".base64");
  const receipt={ordinal:p.ordinal,file_ordinal:p.file_ordinal,part_index:p.part_index,window:n,start:p.start,end_exclusive:p.end_exclusive,member:p.member,role:p.role,raw_identity:p.raw_identity,complete_canonical_base64_identity:rawIdentity,complete_canonical_base64_blob:saved,complete_original_transport:got.proof};
  await io.capturePart(receipt);received.push(receipt);
 }
 const output={schema:"heptatorch.main3908.fixed1071.actual-window-host.v1",status:"PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY",window:n,actual_job:job.id,complete_official_input_identities:input.complete_identities,complete_original_delivery_EOF:end,complete_original_prepared_EOF:preparedEnds[0].value,complete_delivery_proof:proofPin,complete_index:indexPin,complete_parts:received,complete_prepared_log_identity:U.identity(preparedRaw),complete_encoded_characters:proofEncoded+indexEncoded+dataEncoded,complete_raw_bytes_including_index_and_proof:rawTotal,checks:checks.length,complete_checks:checks,all_parts_persisted:true,whole_original_file_completion_still_requires_all_parts_and_hash:true,original_ZIP_or_TAR_received_here:false,original16MiB_global_predicate_passed:false,original_failure_reclassified:false,native_or_Torch_executed:false,application_qualified:false};
 io.captureFinal(output);return output;
}
async function finalizeFile(token,ordinal,receipts,io){
 const d=Plan.data(token);if(!Number.isSafeInteger(ordinal)||ordinal<0||ordinal>=d.plan.complete_files.length)throw Error("fixed complete file ordinal");
 const f=d.plan.complete_files[ordinal],hash=streamSHA.create(),used=[];let offset=0;
 if(receipts.length!==f.complete_parts.length)throw Error("every original file part required before whole completion");
 for(let i=0;i<receipts.length;i++){
  const r=receipts[i],e=f.complete_parts[i];if(r.ordinal!==e.ordinal||r.file_ordinal!==ordinal||r.part_index!==i||r.start!==offset||r.end_exclusive!==e.end_exclusive||!eq(r.raw_identity,e.raw_identity))throw Error("exact contiguous whole-file part");
  const raw=await io.read(r.complete_canonical_base64_blob);
  if(typeof raw!=="string"||!eq(U.identity(raw),r.complete_canonical_base64_identity)||raw.length>900000)throw Error("entire original canonical base64 blob");
  const bytes=codec.decodeBase64(raw);if(base64(bytes)!==raw||!eq(U.identity(bytes),e.raw_identity))throw Error("entire saved arbitrary-byte interval");
  hash.update(bytes);offset+=bytes.length;used.push(r);
 }
 const actual=hash.finish();if(offset!==f.complete_identity.bytes||!eq(actual,f.complete_identity))throw Error("complete original file SHA and EOF");
 const out={schema:"heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1",status:"PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY",ordinal,kind:f.kind,path:f.path,complete_original_identity:f.complete_identity,original_mode:f.original_mode,original_physical:f.original_physical,case_priority:f.case_priority,complete_parts:used,whole_file_SHA_and_EOF_verified:true,arbitrary_bytes_not_assumed_UTF8:true,all_unsafe_original_integer_lexemes_preserved_in_original_bytes:true,largest_original_part_bytes:675000,whole_file_buffer_allocated:false,original16MiB_global_predicate_passed:false,numerical_semantics_checked:false,native_or_application_qualified:false};
 const pin=await io.publish(JSON.stringify(out)+"\n","whole-files/"+String(ordinal).padStart(4,"0")+".json");return{...out,complete_receipt_blob:pin};
}
return{receiveWindow,finalizeFile,base64};
}
