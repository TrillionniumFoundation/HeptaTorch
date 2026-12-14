(function verifyTransport179ce(input,U,codec){
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);},eq=(a,b)=>U.canon(a)===U.canon(b),parse=U.lossless;
const exact=x=>typeof x==="string"&&x.startsWith("__exact_integer__")?x.slice(17):String(x);
const sdk=r=>{need(r&&r.isError!==true,"original positive SDK");const t=r.content.filter(x=>x.type==="text");need(t.length===1,"one SDK JSON body");return parse(t[0].text);};
const pin=(s,p,m)=>{const a=U.pin(s);need(a.bytes===p.bytes&&a.sha256===p.sha256&&(p.git_blob_sha1===undefined||a.git_blob_sha1===p.git_blob_sha1),m);return a;};
const A=parse(input.authority_text),F=parse(input.first_text),S=parse(input.small_text),IF=parse(input.infos_text);
need(eq(Object.keys(A).sort(),["schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"].sort()),"six original H fields");
need(A.schema==="heptatorch.original-H-authority.v1"&&A.job_id==="1a273c95ee5-10ced-179ce","original transport identity");
need(eq(A.request,F.exact_request)&&F.Session_timeout_seconds===120,"whole frozen request and Session120");
need(U.sha256(U.utf8(U.canon(A.request)))===F.request_canonical_sha256&&F.request_canonical_sha256==="70b3ddac6f0f90cb8574b27924a345c5ac5901578b7d81697a80d5969466e4a2","exact request canonical SHA");
need(A.request.timeout_seconds===600&&A.request.cpu_quota_percent===100&&A.request.memory_max_bytes===4294967296&&eq(A.request.env,{}),"unchanged resource and environment bounds");
need(F.original_FIRST.isError!==true&&F.original_FIRST.content.length===1&&F.original_FIRST.content[0].text===A.launch_raw,"complete original FIRST SDK");
const L=parse(A.launch_raw),T=parse(A.terminal_raw);
need(L.job.id===A.job_id&&T.job_id===A.job_id&&L.reused===false,"one unique launch");
for(const k of ["host","executable","args","cwd","idempotency_key"])need(eq(L.job[k],A.request[k]),"launch request "+k);
need(eq(L.job.env_keys,[])&&T.state==="succeeded"&&T.exit_code===0&&T.output_complete===true&&T.output_durable===true&&T.terminal_publication_confirmed===true&&T.timed_out===false&&T.cancelled===false&&T.automatic_retry===false,"complete original succeeded0");
const streams={};
for(const ch of ["stdout","stderr"]){let off=0,text="";const total=T.log_bytes[ch].stored;
 need(Number.isSafeInteger(total)&&total===T.log_bytes[ch].seen&&T.log_synced[ch]===true&&T.log_truncated[ch]===false&&T.log_errors[ch]===null,"complete stream authority");
 for(const raw of A.output_pages_raw){const p=parse(raw),r=p[ch],b=U.utf8(r.text);need(p.job_id===A.job_id&&r.offset===off&&r.next_offset===off+b.length&&r.size===total,"full stream offsets");
  need(b.map(v=>v.toString(16).padStart(2,"0")).join("")===r.bytes_hex,"full stream text/hex");off+=b.length;need(r.eof===(off===total),"exact stream EOF");text+=r.text;}
 need(off===total,"whole stream extent");streams[ch]=text;
}
need(U.utf8(streams.stdout).length===1163&&streams.stderr==="","original actual streams1163/0");
need(S.job_id===A.job_id&&IF.job_id===A.job_id&&S.original_reads.length===3&&IF.original_infos.length===4,"complete small actuals");
const infos=new Map(),infoErrors=[];
for(const row of IF.original_infos){need(row.request.host==="ai395","original info host");if(row.response.isError===true){infoErrors.push(row);continue;}const f=sdk(row.response);need(row.request.path===f.path&&!infos.has(f.path)&&f.mode===384&&f.metadata.mode===384&&f.metadata.link_count===1,"independent0600 singlelink info");infos.set(f.path,f);}
need(infos.size===3&&infoErrors.length===1,"three positive infos and preserved fourth read error");
const emitted=parse(streams.stdout.trimEnd().split("\n").at(-1)),R=parse(S.bodies["report.json"].text),I=parse(S.bodies["index.json"].text),C=parse(S.bodies["request-config.json"].text);
need(eq(emitted.result,R),"whole physical report equals original stdout.result");
for(const row of S.original_reads){const b=S.bodies[row.name],r=sdk(row.response),f=infos.get(row.request.path);need(b&&f&&row.request.host==="ai395"&&row.request.expected_version===f.version&&row.request.offset===0,"version-bound original small read");
 const raw=codec.base64(r.data_base64),s=codec.ascii(raw);need(s===b.text&&r.offset===0&&r.next_offset===raw.length&&r.size===raw.length&&r.eof===true&&r.path===f.path&&r.version===f.version,"complete small original bytes/version/EOF");
 const p=pin(s,b,"complete small body");need(p.bytes===f.size&&p.sha256===f.sha256&&r.chunk_sha256===p.sha256,"small body and whole info same identity");
}
pin(S.bodies["report.json"].text,emitted.report,"physical report pin");
pin(S.bodies["index.json"].text,R.index,"physical index pin");
pin(S.bodies["request-config.json"].text,R.config,"physical config pin");
need(S.bodies["request-config.json"].text===A.request.stdin,"whole frozen request stdin");
need(R.status==="PASS_READ_ONLY_CENSUS_METADATA_LOSSLESS_TRANSPORT"&&R.original_census_job==="1a273bb7283-10ced-178be"&&R.files===1&&R.original_bytes===17591999&&R.compressed_bytes===2081156&&R.parts===47,"actual exact transport report");
for(const k of ["full_original_and_compressed_SHA_verified","all_roundtrips_complete","original_files_unchanged"])need(R[k]===true,"actual report invariant "+k);
for(const k of ["restoration_executed","Torch_executed","native_executed"])need(R[k]===false,"no extra execution "+k);
need(I.schema==="heptatorch.overlap-vjp167.restoration178be-members-transport-index.v1"&&I.files.length===1&&I.original_files===1&&I.original_bytes===17591999&&I.original_census_job===R.original_census_job&&I.original_files_unchanged===true&&I.product_or_reference_reexecuted===false&&I.restoration_executed===false,"complete index envelope");
const obj=I.files[0],parts=obj.parts,original=obj.original,m=obj.original_identity;
need(obj.codec==="zlib-base64"&&obj.full_stream_roundtrip===true&&obj.compressed_bytes===2081156&&parts.length===47,"one complete compressed stream");
need(C.files.length===1&&eq(C.files[0],original)&&C.original_census_job===R.original_census_job,"complete frozen original file row");
need(original.version===[m.device,m.inode,m.bytes,m.mtime_ns,m.ctime_ns].map(exact).join(":")&&m.bytes===original.bytes&&m.mode===original.mode&&m.links===1&&m.type===32768,"lossless full original file identity");
need(original.bytes===17591999&&original.mode===384&&original.sha256==="044a82e217d35dc1749eb99d2311c8199687561f7a9c75bb48a0dfc63559b909","whole restored table identity");
need(input.restoration_result.status==="PASS_FULL_ORIGINAL_H_THREE_SMALL_BODIES_SEVEN_INFOS_AND_ALL25026_RESTORED_MEMBERS"&&input.restoration_result.restored_member_table.bytes===original.bytes&&input.restoration_result.restored_member_table.sha256===original.sha256,"separate unchanged restoration checker full table");
need(infoErrors[0].request.path===original.path,"preserved original table after-info error has exact path");
const restoredInfos=parse(input.restoration_infos_text).original_infos.map(x=>sdk(x.response)),sourceInfo=restoredInfos.find(x=>x.path===original.path);
need(sourceInfo&&sourceInfo.size===original.bytes&&sourceInfo.sha256===original.sha256&&sourceInfo.mode===original.mode&&sourceInfo.version===original.version&&sourceInfo.metadata.link_count===1,"original restoration independent table info");
const received=new Map(),rows=[],readErrors=[];
function add(index,text,version,method,batch){
 const p=parts[index];need(p&&p.index===index&&!received.has(index),"each part exactly once");const raw=codec.base64(text),a=U.pin(text);
 need(a.bytes===p.bytes&&a.sha256===p.sha256&&raw.length===p.raw_bytes&&U.sha256(Array.from(raw))===p.raw_sha256,"part complete outer and compressed inner SHA");
 need(typeof version==="string"&&/^[0-9]+:[0-9]+:[0-9]+:[0-9]+:[0-9]+$/.test(version)&&version.split(":")[2]===String(p.bytes),"exact independent part version");
 received.set(index,text);rows.push({index,path:p.path,offset:p.offset,bytes:p.bytes,sha256:p.sha256,raw_bytes:p.raw_bytes,raw_sha256:p.raw_sha256,version,method,source_batch_actual_git:batch});
}
for(const entry of input.batches){pin(entry.text,entry.pin,"whole original SDK capsule");const b=parse(entry.text);
 if(entry.label==="binary00"){need(b.original_records.length===4,"four original binary attempts");for(const row of b.original_records){
  const p=parts[row.index];need(p&&eq(row.expected,p)&&row.request.host==="ai395"&&row.request.path===p.path&&row.request.offset===0&&row.request.limit===65536,"exact original binary part request");
  if(row.response.isError===true){readErrors.push({batch:entry.pin.git_blob_sha1,index:row.index,method:"binary_read",response:row.response});continue;}
  const r=sdk(row.response),text=codec.ascii(codec.base64(r.data_base64));need(r.path===p.path&&r.offset===0&&r.next_offset===p.bytes&&r.size===p.bytes&&r.eof===true&&r.chunk_sha256===p.sha256,"original complete binary page");
  add(row.index,text,r.version,"binary_read",entry.pin.git_blob_sha1);
 }}else{
  need(b.request.host==="ai395"&&b.request.max_file_bytes===65536&&b.request.max_response_bytes===262144&&eq(b.request.paths,b.indices.map(i=>parts[i].path)),"whole exact original multi-file request");
  if(b.response.isError===true){readErrors.push({batch:entry.pin.git_blob_sha1,indices:b.indices,method:"read_multiple_files",response:b.response});continue;}
  const r=sdk(b.response);need(r.atomic_snapshot===false&&r.encoding==="utf-8"&&r.snapshot_scope==="independent_file"&&r.truncated===false&&r.files.length===b.indices.length,"explicit independent file snapshots");
  const paths=new Set();for(const f of r.files){const index=b.indices.find(i=>parts[i].path===f.path),p=parts[index];need(p&&!paths.has(f.path)&&f.eof===true&&f.size===p.bytes&&f.sha256===p.sha256,"complete original multi-file body");paths.add(f.path);add(index,f.text,f.version,"read_multiple_files",entry.pin.git_blob_sha1);}
 }
}
need(received.size===47&&readErrors.length===4,"all47 complete parts and four original failed attempts retained");
let off=0,joined="";for(let i=0;i<47;i++){const p=parts[i];need(p.index===i&&p.offset===off&&p.mode===384&&p.raw_bytes>0&&p.raw_bytes<=45000&&p.bytes<=60000&&received.has(i),"complete ordered fixed parts");off+=p.raw_bytes;joined+=received.get(i);}
need(off===obj.compressed_bytes&&joined===input.carrier_text,"all original part text equals complete durable carrier");
const cp=pin(joined,input.carrier_pin,"whole actual carrier");const zipped=codec.base64(joined);
need(zipped.length===obj.compressed_bytes&&U.sha256(Array.from(zipped))===obj.compressed_sha256,"whole original compressed SHA");
return {schema:"scope-overlap167-transport179ce-full-original-SDK-and47part-verification-v1",status:"PASS_FULL_ORIGINAL_H_THREE_BODIES_THREE_INFOS_ALL47_PARTS_AND_COMPLETE_CARRIER",job_id:A.job_id,request_canonical_sha256:F.request_canonical_sha256,stdout_bytes:1163,stderr_bytes:0,part_count:47,part_base64_bytes:cp.bytes,compressed_bytes:off,compressed_sha256:obj.compressed_sha256,carrier:cp,restored_table:input.restoration_result.restored_member_table,lossless_original_file_version:original.version,read_failures_preserved:readErrors.length,post_transport_info_error_preserved:infoErrors.length,independent_not_atomic_snapshots:true,part_receipts:rows.sort((a,b)=>a.index-b.index),original_read_errors:readErrors,original_info_error:infoErrors[0],Oracle_executed:false,native_executed:false};
})