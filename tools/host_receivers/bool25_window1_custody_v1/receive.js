function createBoolWindow1HostReview(U,J,UTF8,inputs){
"use strict";
const NS="heptatorch.bool25-window1-original-receipt-custody",REPO="TrillionniumFoundation/HeptaTorch",HEAD="55749d3ec56845446a62d9a213a3c5bdf60bb872",ORIGINAL="36d210adf67441623f4514cfc8145156dd431588";
const INPUTS={
 contract:{bytes:17590,sha256:"0c47d04a690ec52d52851b314bed377ab78f5dc5ad7bcc516536b37a683ea393"},
 source_lock:{bytes:2419,sha256:"7ed4391a609607391f2b266d4e16db221bc9ec8e50487c510ff10418de3373fe"},
 workflow:{bytes:8399,sha256:"90b08481f4aff9d2890fdc27a7744fc3e9e807177e2a3161d080cb45f268a872"},
 official_run:{bytes:13771,sha256:"e2fdab594bdbb0cefedbbec019aa65cb44229cbaae40c07624715a49f2b05cd2"},
 official_jobs:{bytes:2739,sha256:"0ee79e002ac86307dad27f3ee618a5deacfcf2b08b09055a375803b91f25c2e7"},
 official_artifacts:{bytes:794,sha256:"d49980246cb333a358c34a5b3a842d21095e1197b9a40bf4c3dcba475ebfb3aa"},
 relay_log:{bytes:27831,sha256:"257457d04dd8da46f0a4446b1eba308af5fda6a291ba268c9cc3739a87c06bc7"}
};
const COLLECTIONS={
 log:{blob:"72f591e7cb9d8ba5de6bd50decacf73543709289",bytes:67528,sha256:"77f26ea9b809c8a4f8e5f42ad415755c527a82a54113ee63ef3ac74a45d2370e"},
 metadata:{blob:"9ed27d7049161dc95605419a38541d5aecde4dbb",bytes:123194,sha256:"cb646395e224c3bdb0f2ff9ed5f6a7aafbb6a31397ea1146f700d8b85d4ffb9e"}
};
const checks=[],need=(ok,label)=>{checks.push({check:label,passed:!!ok});if(!ok)throw Error("Bool window1 receipt: "+label);};
function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return"["+x.map(canonical).join(",")+"]";return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
const same=(a,b)=>canonical(a)===canonical(b),eq=(a,b,label)=>need(same(a,b),label);
const identity=b=>({bytes:b.length,sha256:U.digest(b)}),parse=s=>J(s).value;
function integer(x){if(Number.isSafeInteger(x))return BigInt(x);if(x&&typeof x==="object"&&Object.keys(x).length===1&&typeof x.exact_integer==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(x.exact_integer))return BigInt(x.exact_integer);throw Error("Bool window1 receipt: exact integer required");}
function pin(p){return p&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&typeof p.sha256==="string"&&/^[0-9a-f]{64}$/.test(p.sha256);}
function safeName(x){return typeof x==="string"&&x.length>0&&!x.includes("\\")&&!x.startsWith("/")&&x.split("/").every(k=>k!==""&&k!=="."&&k!=="..");}
function physical(p,size){
 const fields=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];eq(Object.keys(p).sort(),fields.sort(),"all seven original physical fields");
 const ints=Object.fromEntries(fields.map(k=>[k,integer(p[k])]));
 need(Object.values(ints).every(x=>x>=0n)&&ints.st_ino>0n&&ints.st_nlink===1n&&(ints.st_mode&61440n)===32768n&&ints.st_size===BigInt(size),"complete original regular file physical record");
}
need(inputs&&same(Object.keys(inputs).sort(),Object.keys(INPUTS).sort()),"all seven complete fixed host inputs");
for(const [k,p]of Object.entries(INPUTS)){need(typeof inputs[k]==="string","whole raw input "+k);eq(U.identity(inputs[k]),p,"whole input identity "+k);}
const C=parse(inputs.contract),L=parse(inputs.source_lock),R=parse(inputs.official_run),JOBS=parse(inputs.official_jobs),A=parse(inputs.official_artifacts);
need(C.schema===NS+".contract.v1"&&C.receipt_run===50469059923&&C.windows.length===1&&C.windows[0].job_id===155725689462&&C.metadata_member_paths.length===22,"fixed original contract and window1 population");
need(L.schema===NS+".source-lock.v1"&&Object.keys(L.files).length===16,"all sixteen producer source inputs");
need(R.id===50492146079&&R.run_attempt===1&&R.head_sha===HEAD&&R.head_branch==="hia/continuation-20261215"&&R.status==="completed"&&R.conclusion==="success"&&R.repository.id===1458991568&&R.repository.full_name===REPO&&R.path===C.workflow_path,"whole actual relay run identity");
need(JOBS.total_count===1&&JOBS.jobs.length===1,"whole actual relay job population");
const job=JOBS.jobs[0];need(job.id===155796888487&&job.run_id===R.id&&job.head_sha===HEAD&&job.run_attempt===1&&job.name==="custody"&&job.status==="completed"&&job.conclusion==="success","whole actual custody job");
eq(job.steps.map(s=>[s.number,s.name]),[[1,"Set up job"],[2,"Checkout fixed Bool window1 log and metadata custody sources"],[3,"Verify all whole fixed window1 custody sources"],[4,"Preserve the entire original successful window1 job log"],[5,"Preserve the22 original window1 receipt metadata files"],[6,"Preserve complete original bytes all readbacks and acquisition failures"],[7,"Record complete Bool window1 custody artifact identity"],[14,"Post Checkout fixed Bool window1 log and metadata custody sources"],[15,"Complete job"]],"all nine actual job steps");
need(job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"all original relay steps completed successfully");
need(A.total_count===1&&A.artifacts.length===1,"complete relay artifact population");
const artifact=A.artifacts[0];need(artifact.id===17312264194&&artifact.size_in_bytes===53917984&&artifact.digest==="sha256:8bc6dd14bba6dbc173367833686e8a0590196cdf98b4b8be31ec2744a42fad4b"&&artifact.expired===false&&artifact.workflow_run.id===R.id&&artifact.workflow_run.head_sha===HEAD&&artifact.workflow_run.repository_id===1458991568,"entire relay artifact identity and source");
const observed=[];
for(const line of inputs.relay_log.split("\n")){const p=line.indexOf(" {");if(p<0)continue;try{const v=parse(line.slice(p+1));if(v.collection&&Object.hasOwn(COLLECTIONS,v.kind))observed.push(v);}catch{}}
need(observed.length===2&&new Set(observed.map(r=>r.kind)).size===2,"both and only original collection locators in complete official relay log");
for(const row of observed){const p=COLLECTIONS[row.kind];need(row.original_run===50469059923&&row.original_job===155725689462&&row.collection.whole_remote_readback_equal===true,"original collection bound to complete actual stdout");eq({blob:row.collection.blob,bytes:row.collection.bytes,sha256:row.collection.sha256},p,"whole actual collection locator "+row.kind);}
const CONTEXT={GITHUB_JOB:"custody",GITHUB_REPOSITORY:REPO,GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:"50492146079",GITHUB_SHA:HEAD};
function expectedNames(kind){
 const common=["current-source/source-custody.json",...["before","after"].flatMap(m=>["run","jobs","artifacts"].map(k=>"current-official/"+m+"/"+k+".json"))];
 return kind==="log"?["original-job/complete-window1.log","current-log-acquisition/complete-log-download.json",...common]:
 [...C.metadata_member_paths.map(p=>"original-metadata/"+p),"current-metadata-acquisition/complete-original-ZIP-structure.json","current-metadata-acquisition/complete-original-window1-inventory-proof.json","current-metadata-acquisition/complete-metadata-acquisition.json",...common];
}
function auditCollection(kind,c){
 need(Object.hasOwn(COLLECTIONS,kind),"fixed collection mode");
 need(c.schema===NS+".collection.v1"&&c.kind===kind&&c.original_run===50469059923&&c.original_job===155725689462&&c.original_head===ORIGINAL&&c.original_attempt===1&&c.original_workflow===C.receipt_workflow_path,"exact original collection source");
 need(c.status==="PASS_COMPLETE_FIXED_ORIGINAL_WINDOW1_"+(kind==="log"?"JOB_LOG":"22_METADATA")+"_BYTES"&&c.qualification==="HOLD","original limited collection status");
 for(const k of["original_dedicated_log_failure_reclassified","original_global_export_failure_reclassified","original_application_qualification_recomputed","archived_code_executed","native_executed","Torch_executed","refs_trees_commits_written"])need(c[k]===false,"unchanged limited scope "+k);
 need(c.current_transport_is_separate_from_original_application===true&&c.partitions_combined_are_not_claimed_to_fit_one32MiB===true&&c.maximum_text_bytes_per_partition===33554432,"separate explicit partition budgets");
 eq(c.actual_details.complete_context,CONTEXT,"entire actual relay acquisition context");
 need(c.actual_details.all_sources_physically_unchanged===true&&c.actual_details.complete_official_before_after_equal===true,"source and original official custody retained");
 const names=expectedNames(kind),profile=C.transport_profiles[kind];
 need(c.complete_file_count===names.length&&c.complete_files.length===names.length&&new Set(c.complete_files.map(f=>f.name)).size===names.length,"complete fixed file population");
 eq(c.complete_files.map(f=>f.name),names,"all exact original file names and order");
 let total=0,ordinal=0;const payloads=[];
 for(const [i,f]of c.complete_files.entries()){
  need(f.ordinal===i&&safeName(f.name)&&pin(f.identity),"whole original file descriptor");
  physical(f.physical,f.identity.bytes);total+=f.identity.bytes;
  need(f.parts.length===Math.max(1,Math.ceil(f.identity.bytes/675000)),"all exact complete file parts");
  let offset=0;
  for(const [j,p]of f.parts.entries()){
   need(p.ordinal===ordinal++&&p.file_ordinal===i&&p.part_index===j&&p.byte_start===offset&&p.encoding==="canonical-base64-of-exact-original-bytes","complete part ordering and original byte offset");
   need(pin(p.original_part)&&p.original_part.bytes===Math.min(675000,f.identity.bytes-offset)&&p.byte_end===offset+p.original_part.bytes,"original part exact size");
   const b=p.payload;need(pin(b)&&/^[0-9a-f]{40}$/.test(b.blob)&&b.name==="payloads/part-"+String(p.ordinal).padStart(5,"0")+".b64"&&b.bytes===Math.ceil(p.original_part.bytes/3)*4&&b.bytes<=900000&&b.whole_remote_readback_equal===true,"complete bounded immutable payload");
   offset=p.byte_end;payloads.push(p);
  }
  need(offset===f.identity.bytes,"entire original file covered exactly once");
 }
 need(total===c.complete_raw_bytes&&total<=profile.maximum_all_transfer_raw_bytes&&ordinal===c.complete_payload_count,"entire collection counts and raw bound");
 need(c.partition_count===Math.ceil(ordinal/32)&&c.complete_partitions.length===c.partition_count&&c.partition_count<=profile.maximum_transport_partitions,"all bounded partitions");
 let at=0;
 for(const [i,p]of c.complete_partitions.entries()){
  const end=Math.min(at+32,ordinal),encoded=payloads.slice(at,end).reduce((s,r)=>s+r.payload.bytes,0);
  need(p.index===i&&p.first_payload===at&&p.end_payload===end&&p.name==="transport-index-"+String(i).padStart(3,"0")+".json"&&/^[0-9a-f]{40}$/.test(p.blob)&&pin(p.identity)&&p.index_bytes===p.identity.bytes&&p.index_bytes<=900000&&p.encoded_payload_bytes===encoded,"whole fixed partition descriptor");
  need(encoded+p.index_bytes+(i===c.partition_count-1?COLLECTIONS[kind].bytes:0)<=33554432,"complete partition including its own indexes within32MiB");
  at=end;
 }
 need(at===ordinal,"all payloads assigned to one bounded partition");
 if(kind==="log"){
  eq(c.complete_files[0].identity,c.actual_details.whole_original_log,"whole original log complete identity");
  need(c.complete_files[0].identity.bytes<=33554432&&c.actual_details.whole_original_log_received===true&&c.actual_details.window1_ZIP_downloaded_by_this_stage===false,"log-only original acquisition scope");
 }else{
  const d=c.actual_details;need(d.complete_metadata_count===22&&d.receipt_run===50469059923&&d.receipt_job===155725689462&&d.receipt_head===ORIGINAL&&d.receipt_artifact===17305098098&&d.receipt_window===1,"own original window1 metadata acquisition");
  eq(d.whole_ZIP,C.windows[0].zip,"complete original ZIP identity");
  eq(d.complete_metadata,c.complete_files.slice(0,22).map(f=>({identity:f.identity,name:f.name,role:f.role})),"complete original metadata index");
  need(d.complete_metadata_bytes===c.complete_files.slice(0,22).reduce((s,f)=>s+f.identity.bytes,0)&&d.complete_metadata_bytes<=67108864&&d.original187_body_bytes_exported===false&&d.full_original_ZIP_bytes_exported===false&&d.original_application_qualification_recomputed===false,"whole original metadata only scope");
  eq(c.complete_files.find(f=>f.name==="original-metadata/complete-original-manifest.json").identity,C.original_body_source.manifest,"entire original large manifest retained");
 }
 return {payloads,complete_files:c.complete_files,complete_partitions:c.complete_partitions,complete_raw_bytes:total};
}
const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",map=new Int16Array(128);map.fill(-1);for(let i=0;i<64;i++)map[alphabet.charCodeAt(i)]=i;
function decodeBase64(raw){
 need(typeof raw==="string"&&raw.length<=900000&&raw.length%4===0,"bounded whole base64");
 const padding=raw.endsWith("==")?2:raw.endsWith("=")?1:0,n=raw.length/4*3-padding;need(n>=0,"nonnegative decoded payload");
 const out=new Uint8Array(n);let at=0;
 for(let i=0;i<raw.length;i+=4){
  const last=i+4===raw.length,pad=last?padding:0,a=raw.charCodeAt(i),b=raw.charCodeAt(i+1),c=raw.charCodeAt(i+2),d=raw.charCodeAt(i+3);
  if(!(a<128&&b<128&&map[a]>=0&&map[b]>=0))throw Error("Bool window1 receipt: valid base64 leading sextets");
  const x=map[a],y=map[b],z=pad===2?0:(c<128?map[c]:-1),w=pad>0?0:(d<128?map[d]:-1);
  if(!(z>=0&&w>=0&&(pad!==2||c===61)&&(pad===0||d===61)&&(pad!==2||(y&15)===0)&&(pad!==1||(z&3)===0)))throw Error("Bool window1 receipt: canonical base64 alphabet padding and unused bits");
  if(at<n)out[at++]=(x<<2)|(y>>4);if(at<n)out[at++]=(y<<4)|(z>>2);if(at<n)out[at++]=(z<<6)|w;
 }
 need(at===n,"entire base64 payload decoded");return out;
}
async function receive(kind,read,onFile,onProgress){
 const startChecks=checks.length,cp=COLLECTIONS[kind];need(!!cp,"fixed mode");
 const collectionRaw=await read(cp.blob);eq(U.identity(collectionRaw),{bytes:cp.bytes,sha256:cp.sha256},"entire fixed collection bytes");
 const c=parse(collectionRaw),plan=auditCollection(kind,c),inputRows=[{role:"collection",...cp}],completed=[],small=Object.create(null);
 for(const p of c.complete_partitions){
  const raw=await read(p.blob);eq(U.identity(raw),p.identity,"whole partition bytes");
  const v=parse(raw);need(v.schema===NS+".transport-partition.v1"&&v.kind===kind&&v.status==="PASS_ALL_PART_PAYLOADS_FULLY_READ_BACK"&&v.receipt_run===50469059923&&v.receipt_job===155725689462&&v.receipt_head===ORIGINAL&&v.receipt_attempt===1,"fixed original partition context");
  need(v.partition_index===p.index&&v.partition_count===c.partition_count&&v.first_payload===p.first_payload&&v.end_payload===p.end_payload&&v.encoded_payload_bytes===p.encoded_payload_bytes&&v.partition_text_limit===33554432&&v.includes_final_collection_index===(p.index===c.partition_count-1)&&v.original_application_qualification_recomputed===false&&v.qualification==="HOLD","complete partition descriptors");
  eq(v.complete_payloads,plan.payloads.slice(p.first_payload,p.end_payload),"every full partition payload agrees with original collection");
  inputRows.push({role:"partition",blob:p.blob,...p.identity});
 }
 for(const f of plan.complete_files){
  const bytes=new Uint8Array(f.identity.bytes),partReceipts=[];
  for(const p of f.parts){
   const raw=await read(p.payload.blob);eq(U.identity(raw),{bytes:p.payload.bytes,sha256:p.payload.sha256},"entire immutable payload "+p.ordinal);
   const decoded=decodeBase64(raw);eq(identity(decoded),p.original_part,"all original part bytes "+p.ordinal);bytes.set(decoded,p.byte_start);
   const row={role:"payload",blob:p.payload.blob,bytes:p.payload.bytes,sha256:p.payload.sha256};inputRows.push(row);partReceipts.push({ordinal:p.ordinal,byte_start:p.byte_start,byte_end:p.byte_end,original_part:p.original_part,payload:row});
   if(onProgress)await onProgress({kind,part:p.ordinal+1,total_parts:plan.payloads.length,file:f.ordinal});
  }
  eq(identity(bytes),f.identity,"complete original file bytes "+f.name);
  if(f.identity.bytes<=2097152)small[f.name]={raw:UTF8.decode(bytes)};
  const receipt={ordinal:f.ordinal,name:f.name,role:f.role,identity:f.identity,complete_physical:f.physical,complete_parts:partReceipts};
  completed.push(receipt);if(onFile)await onFile(receipt);
 }
 for(const key of["run","jobs","artifacts"]){
  const name="current-official/before/"+key+".json",after="current-official/after/"+key+".json";
  need(small[name].raw===small[after].raw,"whole original official before and after equality "+key);
  eq(U.identity(small[name].raw),{bytes:C.complete_fixed_receiving_metadata[key].bytes,sha256:C.complete_fixed_receiving_metadata[key].sha256},"whole original official input unchanged "+key);
 }
 const source=parse(small["current-source/source-custody.json"].raw);
 need(source.schema===NS+".source-custody.v1"&&source.status==="PASS_ALL_FIXED_LOG_AND_METADATA_SOURCES","whole producer source custody");
 eq(Object.keys(source.complete_inputs).sort(),Object.keys(L.files).sort(),"all exact fixed producer sources");
 for(const [name,p]of Object.entries(L.files)){eq(source.complete_inputs[name].identity,p,"whole original producer source "+name);physical(source.complete_inputs[name].physical,p.bytes);}
 eq(source.source_lock.identity,INPUTS.source_lock,"whole original source lock");physical(source.source_lock.physical,INPUTS.source_lock.bytes);
 eq(source.workflow.identity,INPUTS.workflow,"whole actual custody workflow");physical(source.workflow.physical,INPUTS.workflow.bytes);
 need(source.workflow.path===C.workflow_path&&source.archived_code_executed===false&&source.original_application_rerun===false&&source.qualification==="HOLD","complete source custody scope");
 for(const[k,v]of Object.entries(CONTEXT))eq(source.current_context[k],v,"whole source context "+k);
 eq(source.current_context.GITHUB_WORKFLOW_REF,REPO+"/"+C.workflow_path+"@refs/heads/hia/continuation-20261215","whole actual workflow ref");
 if(kind==="log"){
  eq(parse(small["current-log-acquisition/complete-log-download.json"].raw),c.actual_details.download,"whole original log download receipt");
  const d=c.actual_details.download;need(d.status===200&&d.complete_EOF===true&&d.whole_log_received===true&&d.partial_range_requested===false&&d.authorization_forwarded===false,"whole unmodified log download to EOF");
  eq(d.complete_identity,c.complete_files[0].identity,"whole original log download identity");eq(d.physical,c.complete_files[0].physical,"complete original log physical state");
 }else{
  eq(U.identity(small["current-metadata-acquisition/complete-original-ZIP-structure.json"].raw),c.actual_details.structure,"whole original ZIP structure receipt");
  eq(U.identity(small["current-metadata-acquisition/complete-original-window1-inventory-proof.json"].raw),c.actual_details.inventory_proof,"whole original window1 inventory receipt");
 }
 return {schema:NS+".host-complete-byte-receive.v1",status:"PASS_COMPLETE_ORIGINAL_WINDOW1_"+(kind==="log"?"LOG":"22_METADATA")+"_AND_CUSTODY_BYTES_ONLY",kind,complete_original_files:completed,complete_input_readbacks:inputRows,complete_raw_bytes:plan.complete_raw_bytes,complete_part_count:plan.payloads.length,complete_partition_count:c.partition_count,check_count:checks.length-startChecks,checks:checks.slice(startChecks),whole_fixed_inputs:INPUTS,whole_collection:cp,official_relay:{run:50492146079,job:155796888487,head:HEAD,artifact:17312264194},original_run:50469059923,original_job:155725689462,original_head:ORIGINAL,original_application_qualification_recomputed:false,full_original_ZIP_decoded_by_host:false,original187_body_bytes_received_by_this_receiver:false,original_dedicated_log_failure_reclassified:false,original_global_export_failure_reclassified:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_FOR_COMPLETE_ORIGINAL_APPLICATION_SEMANTICS"};
}
return Object.freeze({auditCollection,decodeBase64,receive,complete_input_pins:INPUTS,complete_collection_pins:COLLECTIONS,source_admission_checks:checks.slice()});
}
return createBoolWindow1HostReview;
