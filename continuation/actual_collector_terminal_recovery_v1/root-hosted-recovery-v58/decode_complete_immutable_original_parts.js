function createImmutableOriginalPartsDecoder(H) {
"use strict";
const fields=["blob_sha","bytes","sha256"];
function need(ok,message){if(!ok)throw Error(message);}
function samePin(a,b){return !!a&&!!b&&fields.every(k=>a[k]===b[k]);}
function pin(a){need(a&&typeof a==="object"&&Object.keys(a).length===3&&/^[0-9a-f]{40}$/.test(a.blob_sha)&&Number.isSafeInteger(a.bytes)&&a.bytes>=0&&/^[0-9a-f]{64}$/.test(a.sha256),"exact complete identity");return a;}
function decodeTerminal(raw,marker){
 need(typeof raw==="string"&&typeof marker==="string"&&marker.endsWith(" "),"raw log and fixed marker");
 const frames=[];
 for(const original of raw.split("\n")){
  const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");
  if(line.startsWith(marker))frames.push(JSON.parse(line.slice(marker.length)));
 }
 need(frames.length>=3,"complete immutable manifest begin/parts/end required");
 const first=frames[0],last=frames[frames.length-1],parts=frames.slice(1,-1);
 need(first.kind==="begin"&&last.kind==="end"&&first.role==="immutable-report-parts-manifest"&&last.role===first.role,"exact manifest begin/end");
 pin(first.identity);pin(last.identity);
 need(samePin(first.identity,last.identity)&&last.complete_EOF===true,"same full manifest identity and EOF");
 need(Number.isSafeInteger(first.part_count)&&first.part_count>0&&first.part_count<=128&&first.part_count===last.part_count&&first.part_count===parts.length,"closed bounded frame count");
 let offset=0,joined="";
 for(let i=0;i<parts.length;i++){
  const p=parts[i];pin(p.identity);
  need(p.kind==="part"&&p.role===first.role&&p.ordinal===i&&p.offset===offset&&typeof p.utf8==="string","exact ordered UTF8 frame");
  const got=H.identity(p.utf8);need(samePin(got,p.identity)&&got.bytes>0&&got.bytes<=16384,"complete per-frame identity");
  offset+=got.bytes;joined+=p.utf8;
 }
 need(samePin(H.identity(joined),first.identity)&&offset===first.identity.bytes,"complete joined manifest identity");
 return {raw:joined,identity:first.identity,frame_count:frames.length,part_count:parts.length,context:first.context};
}
function validateManifest(value,K,request,actual){
 need(K.targets.length===10||K.targets.length===11,"fixed10or11 profile");
 const canonical=x=>Array.isArray(x)?x.map(canonical):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x);
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 need(value.schema==="heptatorch."+(K.targets.length===11?"typed-common":"mean-comparisons")+".complete-reader-output-immutable-parts.v1","exact current complete manifest schema");
 need(eq(value.reader_origin,K.reader_origin)&&eq(value.source_artifact,K.artifact),"entire fixed origin and archive contract");
 need(value.status==="PASS_ALL_"+(K.targets.length===11?"ELEVEN":"TEN")+"_ORIGINAL_FILES_AND_COMPLETE_IMMUTABLE_PARTS","complete successful original transport only");
 need(value.session_id===K.session_id&&value.repository===K.repository&&samePin(value.request,request)&&value.request.path===request.path,"fixed request and session");
 need(value.reader_origin.run_id===K.reader_origin.run_id&&value.reader_origin.job_id===K.reader_origin.job_id&&value.reader_origin.head===K.reader_origin.head&&value.source_artifact.id===K.artifact.id&&value.source_artifact.archive_bytes===K.artifact.archive_bytes&&value.source_artifact.archive_sha256===K.artifact.archive_sha256,"fixed original reader and exact new archive");
 pin(value.archive_identity);need(value.archive_identity.bytes===K.artifact.archive_bytes&&value.archive_identity.sha256===K.artifact.archive_sha256,"whole ZIP identity");
 need(value.original_files_JSON_reserialized===false&&value.source_data_executed===false&&value.old_archive_or_log_budget_reopened===false&&value.refs_or_trees_or_commits_written===false&&value.actual_native===false&&value.qualification===false&&value.all_complete_GET_verified===true,"complete original transport status");
 const proof=value.complete_offline_SOURCE_readback;
 need(proof.status==="PASS_COMPLETE_32_CONTROL_STOPPED_SOURCE_READBACK"&&proof.controls===32&&proof.complete_files===65&&proof.complete_directories===3&&proof.actual_CPython_source===true&&proof.actual_network===false&&proof.archive_session_opened===false&&proof.actual_native===false&&proof.qualification===false,"actual stopped SOURCE32 requirement");
 need(proof.context.GITHUB_REPOSITORY===K.repository&&proof.context.GITHUB_REF===K.branch&&proof.context.GITHUB_SHA===actual.head&&proof.context.GITHUB_RUN_ID===String(actual.run)&&proof.context.GITHUB_RUN_ATTEMPT==="1"&&samePin(proof.request,request)&&proof.request.path===request.path,"same actual job SOURCE context");
 need(JSON.stringify(proof.control_names)===JSON.stringify(K.source_names)&&Array.isArray(proof.complete_source_files)&&proof.complete_source_files.length===64,"all32 SOURCE names and64 subordinate files");
 need(Array.isArray(value.files)&&value.files.length===K.targets.length&&value.original_file_count===K.targets.length&&value.part_bytes===400000,"exact original file set and part limit");
 let bytes=0,partCount=0;const pending=[],paths=new Set();
 for(let n=0;n<K.targets.length;n++){
  const f=value.files[n],t=K.targets[n];pin(f.identity);
  need(f.role===t.role&&f.exact_member===t.member&&f.identity.bytes<=t.limit&&(t.identity===null||samePin(f.identity,t.identity)),"exact original role/member/known identity");
  need(Number.isSafeInteger(f.part_count)&&f.part_count>=1&&f.part_count===f.parts.length&&f.zero_byte_original_preserved===(f.identity.bytes===0),"complete file part count and empty preservation");
  let offset=0;
  for(let i=0;i<f.parts.length;i++){
   const p=f.parts[i],q=p.pin;pin({blob_sha:q.blob_sha,bytes:q.bytes,sha256:q.sha256});
   need(p.ordinal===i&&p.offset===offset&&q.path===K.retained_parts_prefix+t.role+"/part-"+String(i).padStart(3,"0")+".txt"&&!paths.has(q.path),"ordered original part path and offset");
   need(q.bytes<=400000&&(f.identity.bytes===0?f.parts.length===1&&q.bytes===0:q.bytes>0),"bounded part and zero-byte case");
   paths.add(q.path);offset+=q.bytes;partCount++;pending.push({role:t.role,ordinal:i,offset:p.offset,pin:q});
  }
  need(offset===f.identity.bytes,"complete declared file size");
  bytes+=offset;
 }
 need(bytes===value.original_total_bytes&&bytes<=67108864&&partCount===value.exact_part_count&&partCount>=K.targets.length&&partCount<=180,"exact aggregate byte and part budget");
 need(value.network_budget.API_requests===1&&value.network_budget.storage_requests===1&&value.network_budget.blob_POSTs===partCount&&value.network_budget.blob_GETs===partCount&&value.network_budget.automatic_retries===0,"actual independent single session budget");
 need(Array.isArray(value.part_receipts)&&value.part_receipts.length===pending.length,"all immutable complete receipts");
 for(let i=0;i<pending.length;i++){
  const p=pending[i],r=value.part_receipts[i];
  need(r.role===p.role&&r.ordinal===p.ordinal&&r.offset===p.offset&&samePin(r.pin,p.pin)&&r.pin.path===p.pin.path&&samePin(r.identity,p.pin)&&r.POST_status===201&&r.GET_status===200&&r.complete_GET_readback===true&&r.complete_UTF8_roundtrip===true&&r.original_bytes_not_JSON_reserialized===true&&r.fixed_repository===K.repository&&r.immutable_blob_only===true&&r.refs_or_trees_or_commits_written===false,"complete exact ordered immutable part receipt");
 }
 return {pending,original_files:value.files.length,total_bytes:bytes,part_count:partCount};
}
function joinOriginal(file,bodies){
 need(Array.isArray(bodies)&&bodies.length===file.parts.length,"all complete original part bodies required");
 let raw="",bytes=0;
 for(let i=0;i<bodies.length;i++){need(typeof bodies[i]==="string"&&samePin(H.identity(bodies[i]),file.parts[i].pin),"full original part body identity");raw+=bodies[i];bytes+=file.parts[i].pin.bytes;}
 need(bytes===file.identity.bytes&&samePin(H.identity(raw),file.identity),"complete original reconstructed bytes and three identities");
 return {role:file.role,identity:file.identity,raw,part_count:bodies.length,complete_original_bytes_reconstructed:true};
}
return {decodeTerminal,validateManifest,joinOriginal};
}