function createNative3908PriorCaptureReader(U, UTF8, J, parseJSON) {
"use strict";
function need(v,m){if(!v)throw Error("native3908 fixed continuation prior: "+m);}
function same(a,b,m){need(J.equal(a,b),m);}
function decode(raw){const q=parseJSON(raw);need(q.stats.complete_parse&&q.stats.duplicate_keys_rejected,"complete strict lossless prior JSON");return q.value;}
function id(pin){need(pin&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete prior identity");return{bytes:pin.bytes,sha256:pin.sha256};}
function path(p){need(typeof p==="string"&&!p.startsWith("/")&&!p.includes("\\")&&p.split("/").every(x=>x&&x!=="."&&x!==".."),"safe fixed prior path");}
function prepare(profile, raws) {
 const failure=decode(raws.failure),pending=decode(raws.pending),resolution=decode(raws.resolution),index=decode(raws.pending_index),progress=decode(raws.progress),roster=decode(raws.roster);
 const state=failure.state;
 need(failure.schema==="heptatorch.main3908.original85-host.complete-failure.v1"&&state.schema==="heptatorch.main3908.original85-host.actual-state.v1","entire original failure shape");
 need(state.phase==="INCOMPLETE_ORIGINAL85_RECEIVER_FAILURE"&&state.receiver_calls===1&&state.file_captures===75&&state.complete_files.length===74&&state.complete_return_captured===false,"fixed original terminal boundary");
 need(state.IO.length===418&&state.events.length===74&&state.storage.length===216,"all original IO/events/storage present");
 same(state.start,profile.original_START,"complete original durable START");
 need(failure.has_pending_file===true&&failure.has_pending_write===true&&failure.complete_result_already_captured===false,"complete original pending state");
 const create=state.IO[416],read=state.IO[417];
 need(create.kind==="CREATE"&&create.status==="CREATED_AWAITING_FULL_READBACK"&&create.automatic_retries===0&&read.kind==="READ"&&read.status==="FAILED_OR_UNKNOWN_READ","exact original create/read failure");
 same(create.expected,profile.original_pending_blob,"fixed actual pending original bytes");
 same(read.expected,create.expected,"failed read of the already created exact object");
 need(create.returned_blob_sha===create.expected.blob_sha,"create returned the exact expected immutable SHA");
 for(const row of state.IO.slice(0,416))need(row.status==="COMPLETE_REMOTE_READBACK","all earlier original IO completed");
 need(resolution.original_actual_cell==="g30:111"&&resolution.raw_string_received===true&&resolution.isError===false&&resolution.complete_raw_equals_pending===true&&resolution.complete_identity_matches===true&&resolution.new_create_calls===0&&resolution.new_decoder_calls===0&&resolution.original_failure_changed===false,"complete captured object resolved by readonly identity");
 same(resolution.target,create.expected,"fixed readonly resolution target");
 same(resolution.observed,id(create.expected),"independently re-read pending whole identity");
 need(resolution.observed_git_blob===create.expected.blob_sha,"readonly pending Git identity");
 same(pending.complete_original_raw_at_existing_blob,create.expected,"whole captured raw preserved at fixed existing blob");
 need(pending.original_actual_cell==="g30:111"&&pending.prior_failure_unchanged===true&&pending.decoder_reinvoked===false&&pending.create_retried===false&&pending.complete_raw_remote_readback_after_failure===true,"explicit post-terminal persistence only");
 need(pending.complete_persisted_parts_at_original_failure.length===0&&pending.original_path==="windows/1/selected/linker-bind/result.json","exact uncompleted original file");
 same(index.complete_identity,pending.complete_identity,"post-terminal index whole capture");
 same(index.metadata,pending.complete_metadata,"complete original captured metadata");
 need(index.path===pending.original_path&&index.parts.length===1,"single original captured part persisted after failure");
 same(index.parts[0],{index:0,start:0,end_exclusive:create.expected.bytes,path:create.path,...create.expected},"exact already-created original part, no recreate");
 const extra={path:index.path,complete_identity:index.complete_identity,index:{path:profile.original_output_prefix+"/complete-files/"+index.path+".index.json",...profile.prior_sources.pending_index},parts:index.parts,complete_remote_readback:true};
 const rows=state.complete_files.concat([extra]),byPath=new Map(),allStorage=new Map(roster.map(x=>[x.path,x]));
 need(rows.length===75&&allStorage.size===roster.length,"all seventy-five distinct complete captured file receipts");
 for(const row of rows){
  path(row.path);need(!byPath.has(row.path)&&row.complete_remote_readback===true&&row.complete_identity.bytes<=16777216,"one complete bounded prior file");
  same(id(row.index),id(allStorage.get(row.index.path)),"prior full index in fixed durable roster");
  need(row.index.blob_sha===allStorage.get(row.index.path).blob_sha&&row.index.path===profile.original_output_prefix+"/complete-files/"+row.path+".index.json","exact original index namespace and Git object");
  let end=0;
  for(let k=0;k<row.parts.length;k++){
   const part=row.parts[k];need(part.index===k&&part.start===end&&part.end_exclusive===end+part.bytes&&part.bytes<=675000&&part.path===profile.original_output_prefix+"/complete-files/"+row.path+".parts/part-"+String(k).padStart(4,"0")+".utf8","all complete prior part ranges and paths");
   same({path:part.path,blob_sha:part.blob_sha,bytes:part.bytes,sha256:part.sha256},allStorage.get(part.path),"every prior raw part in fixed durable roster");end=part.end_exclusive;
  }
  need(row.parts.length>0&&end===row.complete_identity.bytes,"whole prior EOF with exact partition");byPath.set(row.path,row);
 }
 need(rows.filter(x=>/\/selected\//.test(x.path)).length===43,"all forty-three previously captured original reports");
 need(rows.filter(x=>x.path.startsWith("windows/0/")).length===38&&rows.filter(x=>x.path.startsWith("windows/1/")).length===37&&rows.every(x=>/^windows\/[01]\//.test(x.path)),"complete window0 and precise window1 prefix only");
 same(progress.confirmed_decoded_streams,131,"original proven stream count");same(progress.confirmed_decoded_chunks,542,"original proven chunk count");same(progress.confirmed_decoded_raw_bytes,51745495,"original proven raw count");
 need(progress.never_processed_remaining_streams===79&&progress.complete_return_captured===false&&progress.original_receiver_calls===1,"original incomplete boundary retained");
 return{byPath,used:new Set(),readbacks:[],proof:{original_actual_cell:"g30:111",original_failure:profile.prior_sources.failure,original_START:profile.original_START,complete_prior_files:75,complete_prior_original_reports:43,previously_decoded_streams:131,previously_decoded_chunks:542,previously_decoded_raw_bytes:51745495,remaining_never_processed_streams:79,original_failure_preserved:true,all_original_prior_immutable_locations_bound:true,prior_raw_bodies_re_read_yet:false}};
}
async function read(prior, wanted, readPin) {
 need(prior.byPath.has(wanted)&&!prior.used.has(wanted),"one complete prior raw file read exactly once");
 const row=prior.byPath.get(wanted),rawIndex=await readPin(row.index,"complete old captured file index "+wanted);
 same(U.identity(rawIndex),id(row.index),"complete old index raw identity");
 const index=decode(rawIndex);
 need(index.schema==="heptatorch.main3908.original85-host.complete-file-index.v1"&&index.path===wanted&&index.complete_UTF8_reconstruction===true&&index.whole_file_captured_before_remote_IO===true&&index.maximum_part_bytes===675000&&index.all_parts_complete_remote_readback===true,"complete exact original index contract");
 same(index.complete_identity,row.complete_identity,"whole old file identity");same(index.parts,row.parts,"all original old part rows");
 const pieces=[];let total=0;
 for(const part of row.parts){const raw=await readPin(part,"complete old captured raw part "+wanted+" "+part.index);same(U.identity(raw),id(part),"complete remote original old part");const bytes=U.utf8(raw);need(UTF8.decode(bytes)===raw&&bytes.length===part.end_exclusive-part.start,"complete original UTF8 part bytes");pieces.push(raw);total+=bytes.length;}
 need(total===row.complete_identity.bytes&&total<=16777216,"bounded whole old file range");const raw=pieces.join("");same(U.identity(raw),row.complete_identity,"whole original old file reconstructed and rehashed");
 prior.used.add(wanted);prior.readbacks.push({path:wanted,complete_identity:row.complete_identity,index:row.index,parts:row.parts.length,complete_remote_original_raw_readback:true,original_compressed_streams_redecoded:false});
 return{raw,metadata:index.metadata,storage:row};
}
function finish(prior){need(prior.used.size===75&&prior.used.size===prior.byPath.size,"every previously captured complete file re-read exactly once");return{...prior.proof,prior_raw_bodies_re_read_yet:true,complete_original_prior_raw_readbacks:prior.readbacks,all_complete_prior_immutable_bytes_rehashed:true};}
return{prepare,read,finish};
}
