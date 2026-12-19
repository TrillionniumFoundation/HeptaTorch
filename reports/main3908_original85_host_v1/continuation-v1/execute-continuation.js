async function executeNative3908Original85Continuation(ready, context) {
"use strict";
const required=["readBlobRaw","createBlobRaw","load","store"];
for(const k of required)if(typeof context[k]!=="function")throw Error("native3908 host context missing "+k);
if(context.authorization!=="ROOT_REVIEWED_ORIGINAL3908_85_REPORT_CONTINUATION_V1")throw Error("explicit fixed85 host authorization required");
const U=new Function(ready.complete_utilities.identity.raw)();
const UTF8=new Function(ready.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()();
const Git=new Function("return ("+ready.complete_utilities.git_identity.raw+");")()(UTF8);
for(const x of Object.values(ready.complete_utilities)){const p=U.identity(x.raw);if(p.bytes!==x.pin.bytes||p.sha256!==x.pin.sha256)throw Error("whole original utility pin");}
const prefix="native3908-original85-continuation:"+ready.output_prefix+"/";
let state=context.load(prefix+"STATE");
function rawError(e){return{type:e?.name||"Error",message:String(e?.message??e),stack:String(e?.stack??""),detail:e?.detail??null};}
function requireTrue(v,m){if(!v)throw Error("native3908 actual host: "+m);}
const basic=v=>JSON.stringify(v,null,2)+"\n";
let J=null;const json=v=>J?J.write(v)+"\n":basic(v);
const saveState=()=>context.store(prefix+"STATE",state);
async function bounded(p,label){let timer;try{return await Promise.race([p,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("UNKNOWN_IO_TIMEOUT_45000: "+label)),45000);})]);}finally{clearTimeout(timer);}}
async function read(pin,label){const row={ordinal:state.IO.length,kind:"READ",label,expected:pin,status:"STARTED"};state.IO.push(row);saveState();try{const raw=await bounded(context.readBlobRaw(pin.blob_sha),"read "+label);requireTrue(typeof raw==="string","entire Git blob string");const id=U.identity(raw);requireTrue(id.bytes===pin.bytes&&id.sha256===pin.sha256&&Git.gitBlob(U.utf8(raw))===pin.blob_sha,"entire remote blob identity "+label);row.status="COMPLETE_REMOTE_READBACK";row.observed=id;saveState();return raw;}catch(e){row.status="FAILED_OR_UNKNOWN_READ";row.error=rawError(e);saveState();throw e;}}
const written=new Map();
async function freeze(path,raw){
 const id=U.identity(raw),sha=Git.gitBlob(U.utf8(raw)),pin={blob_sha:sha,...id};
 context.store(prefix+"PENDING_WRITE",{path,raw,pin});
 if(written.has(sha)){const q=written.get(sha);requireTrue(q.bytes===id.bytes&&q.sha256===id.sha256,"same complete already remotely verified byte object");state.storage.push({path,...pin,reuses_complete_remote_readback:true});saveState();context.store(prefix+"PENDING_WRITE",null);return pin;}
 const row={ordinal:state.IO.length,kind:"CREATE",path,expected:pin,status:"STARTED",automatic_retries:0};
 state.IO.push(row);saveState();
 let created=null;
 try{
  const response=await bounded(context.createBlobRaw(raw),"create "+path);
  const actual=typeof response==="string"?response:response?.sha;
  requireTrue(actual===sha,"create returns exact expected Git SHA");
  row.returned_blob_sha=actual;row.status="CREATED_AWAITING_FULL_READBACK";saveState();created=actual;
 }catch(e){
  row.status="UNKNOWN_CREATE_OUTCOME";row.error=rawError(e);saveState();
  try{const actual=await read(pin,"resolve unknown create by expected SHA only "+path);requireTrue(actual===raw,"unknown-create exact original whole bytes");row.status="RESOLVED_COMPLETE_BY_READONLY_EXPECTED_SHA";row.resolution="readonly expected SHA, no repeat create";saveState();created=sha;}catch(resolution){row.resolution_error=rawError(resolution);saveState();throw e;}
 }
 if(row.status!=="RESOLVED_COMPLETE_BY_READONLY_EXPECTED_SHA"){
  const actual=await read(pin,"whole created blob readback "+path);requireTrue(actual===raw,"whole created raw bytes equal captured bytes");row.status="COMPLETE_REMOTE_READBACK";saveState();
 }
 requireTrue(created===sha,"complete exact new immutable blob");
 written.set(sha,pin);state.storage.push({path,...pin,reuses_complete_remote_readback:false});saveState();context.store(prefix+"PENDING_WRITE",null);return pin;
}
function split(raw){
 const bytes=U.utf8(raw),parts=[];if(bytes.length===0)return[{index:0,start:0,end:0,raw:"",identity:U.identity("")}];
 for(let at=0,index=0;at<bytes.length;index++){let end=Math.min(bytes.length,at+675000);while(end<bytes.length&&(bytes[end]&192)===128)end--;requireTrue(end>at&&end-at<=675000,"complete nonempty UTF8 persistence boundary");const piece=UTF8.decode(bytes.subarray(at,end));parts.push({index,start:at,end,raw:piece,identity:U.identity(piece)});at=end;}
 return parts;
}
async function persistFile(path,raw,metadata){
 requireTrue(typeof raw==="string"&&typeof path==="string"&&!path.startsWith("/")&&path.split("/").every(p=>p&&p!=="."&&p!==".."),"one explicit relative complete output");
 const identity=U.identity(raw);requireTrue(identity.bytes<=16777216,"one whole captured original file within16MiB");
 requireTrue(metadata.complete_identity===undefined||J.equal(metadata.complete_identity,identity),"captured metadata complete identity");
 const frozenMetadata=J.frozenCopy(metadata),pending={path,raw,complete_identity:identity,metadata:frozenMetadata,complete_persisted_parts:[]};
 context.store(prefix+"PENDING_FILE",pending);
 state.maximum_live_file_bytes=Math.max(state.maximum_live_file_bytes,identity.bytes);state.file_captures++;saveState();
 const parts=split(raw),rows=[];
 for(const p of parts){
  const out=ready.output_prefix+"/complete-files/"+path+".parts/part-"+String(p.index).padStart(4,"0")+".utf8",pin=await freeze(out,p.raw);
  const row={index:p.index,start:p.start,end_exclusive:p.end,path:out,...pin};rows.push(row);pending.complete_persisted_parts=rows.slice();context.store(prefix+"PENDING_FILE",pending);
 }
 const index={schema:"heptatorch.main3908.original85-host.complete-file-index.v1",path,complete_identity:identity,metadata:frozenMetadata,parts:rows,complete_UTF8_reconstruction:true,whole_file_captured_before_remote_IO:true,maximum_part_bytes:675000,all_parts_complete_remote_readback:true};
 const indexRaw=json(index),indexPath=ready.output_prefix+"/complete-files/"+path+".index.json",indexPin=await freeze(indexPath,indexRaw);
 const receipt={path,complete_identity:identity,index:{path:indexPath,...indexPin},parts:rows,complete_remote_readback:true};
 state.complete_files.push(receipt);saveState();context.store(prefix+"PENDING_FILE",null);return receipt;
}
async function persistCapturedOnly(){
 requireTrue(state&&context.mode==="persist-captured-only","explicit existing captured-only operation");
 const raw=context.load(prefix+"COMPLETE_RESULT_RAW");requireTrue(typeof raw==="string"&&state.receiver_calls===1&&state.complete_return_captured===true,"complete original return captured once");
 requireTrue(!context.load(prefix+"PENDING_WRITE"),"unknown pending write requires separate exact readonly resolution");
 J=new Function(context.load(prefix+"EXACT_JSON_SOURCE")+"\nreturn createNative3908HostJSON;")()();
 for(const r of state.storage)if(r.reuses_complete_remote_readback===false)written.set(r.blob_sha,{blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256});
 const result=await persistFile("complete-host-result.json",raw,{kind:"complete_original_host_result",complete_identity:U.identity(raw)});
 state.phase="COMPLETE_CAPTURED_RESULT_PERSISTED";state.result=result;saveState();return{status:state.phase,result,receiver_calls:state.receiver_calls,decoder_reinvoked:false};
}
if(context.mode==="persist-captured-only")return await persistCapturedOnly();
requireTrue(context.mode==="decode-and-persist","one explicit fixed decode mode");
requireTrue(state===undefined||state===null,"no existing START or guard may be replaced");
state={schema:"heptatorch.main3908.original85-host.continuation-actual-state.v1",prior_file_reads:0,phase:"ADMIT_FIXED_CONTINUATION_INPUTS",authorization:context.authorization,receiver_calls:0,file_captures:0,complete_return_captured:false,maximum_live_file_bytes:0,IO:[],events:[],storage:[],complete_files:[],original_native_reexecuted:false,actual_original_archive_downloads:0,automatic_unknown_write_retries:0};
saveState();
try{
 const profileRaw=await read(ready.fixed_inputs,"complete frozen continuation profile");
 const profile=JSON.parse(profileRaw);
 requireTrue(profile.schema==="heptatorch.main3908.original85-host.continuation-inputs.v1"&&profile.output_prefix===ready.output_prefix&&profile.authorization===context.authorization,"exact new continuation namespace and root authorization");
 const originalReadyRaw=await read(profile.original_ready,"entire original unchanged Ready");
 const originalReady=JSON.parse(originalReadyRaw);
 requireTrue(originalReady.output_prefix===profile.original_output_prefix&&originalReady.fixed_inputs.blob_sha===profile.original_fixed_inputs.blob_sha&&originalReady.actual_executor.blob_sha===profile.original_executor.blob_sha&&profile.output_prefix!==profile.original_output_prefix,"complete original input/entry and separate new output");
 const inputRaw=await read(profile.original_fixed_inputs,"complete unchanged original host input");
 const input=JSON.parse(inputRaw);
 requireTrue(input.output_prefix===profile.original_output_prefix&&input.authorization==="ROOT_REVIEWED_ORIGINAL3908_85_REPORT_HOST_RECEIVE_V1","entire unchanged original producer/profile authorization retained");
 await read(profile.original_executor,"complete original executor source preserved and never invoked");
 const code={};
 for(const[name,p]of Object.entries(input.host_sources))code[name]=await read(p,"complete original host source "+name);
 const continuation={};for(const[name,p]of Object.entries(profile.continuation_sources))continuation[name]=await read(p,"complete continuation source "+name);
 J=new Function(code["exact-json.js"]+"\nreturn createNative3908HostJSON;")()();context.store(prefix+"EXACT_JSON_SOURCE",code["exact-json.js"]);
 const parseJSON=new Function(code["strict-json.js"])();
 const codecCapsule=parseJSON(code["codec-capsule.json"]).value,codec=new Function(codecCapsule.codec.source)();
 const streamingSHA256=new Function(code["streaming-sha256.js"]+"\nreturn createStreamingSHA256;")()();
 const decoder=new Function(code["strict12-receiver.js"]+"\nreturn createShort32FailureReceiver;")()(U.identity,codec,parseJSON,streamingSHA256);
 const scan=new Function(code["log-census.js"]+"\nreturn scanNative3908WindowLog;")();
 const B=new Function(code["bindings.js"]+"\nreturn createNative3908ReportBindings;")()(U,J,parseJSON);
 const receive=new Function(continuation["receive-continuation.js"]+"\nreturn receiveNative3908Original85Continuation;")();
 const P=new Function(continuation["prior-captures.js"]+"\nreturn createNative3908PriorCaptureReader;")()(U,UTF8,J,parseJSON);
 const priorRaw={};for(const[name,p]of Object.entries(profile.prior_sources))priorRaw[name]=await read(p,"complete original failed attempt "+name);
 const prior=P.prepare(profile,priorRaw);state.prior_source_admission=prior.proof;saveState();
 const producer={},official={};
 for(const[name,p]of Object.entries(input.producer_sources))producer[name]=await read(p,"complete fixed producer source "+name);
 await read(input.producer_workflow,"complete producing workflow");
 for(const name of ["run","jobs","artifacts"])official[name]=await read(input.official[name],"complete receiving official "+name);
 const ctx=B.prepare(input,producer,official);
 const start={schema:"heptatorch.main3908.original85-host.continuation-actual-start.v1",mode:"decode-and-persist",authorization:context.authorization,fixed_input:ready.fixed_inputs,original_fixed_input:profile.original_fixed_inputs,complete_host_sources:input.host_sources,complete_continuation_sources:profile.continuation_sources,complete_prior_sources:profile.prior_sources,complete_prior_source_admission:prior.proof,original_receiving_run:input.receiving,original_failed_run:ctx.contract.original,original_artifact:ctx.contract.artifact_id,output_prefix:ready.output_prefix,original_output_prefix:profile.original_output_prefix,source_admission:ctx.proof,receiver_calls_before:0,complete_original_reports_captured_in_previous_attempt:43,newly_decoded_streams_before:0,newly_decoded_streams_expected:79,previously_decoded_streams_for_raw_readback_only:131,original_receiver_reinvoked:false,complete_result_capture_precedes_IO:true,maximum_live_original_file_bytes:16777216,maximum_persistence_part_bytes:675000,unknown_create_policy:"only readonly expected SHA resolution; no create retry",native_Torch_or_archive_reexecution:false};
 const startRaw=json(start);context.store(prefix+"START_RAW",startRaw);
 const startPin=await freeze(ready.output_prefix+"/START.json",startRaw);state.start=startPin;state.phase="DURABLE_START_COMPLETE_REMOTE_READBACK";saveState();
 if(typeof context.notify==="function")context.notify({phase:state.phase,START:startPin});
 const io={readOriginal:p=>read(p,"whole fixed original window log "+p.window),persistFile,
  readPrior:async path=>{const old=await P.read(prior,path,read);state.prior_file_reads++;state.maximum_live_file_bytes=Math.max(state.maximum_live_file_bytes,U.identity(old.raw).bytes);saveState();return old;},
  finishPrior:()=>P.finish(prior),
  event:event=>{const frozen=J.frozenCopy(event);state.events.push(frozen);state.phase=event.phase;saveState();if(typeof context.notify==="function"&&(event.phase==="COMPLETE_WINDOW_BOUND"||(event.phase==="COMPLETE_FILE_PERSISTED_AND_BOUND"&&event.complete_files%25===0)))context.notify(frozen);},
  captureResult:raw=>{requireTrue(typeof raw==="string"&&!state.complete_return_captured,"one complete synchronous return capture");context.store(prefix+"COMPLETE_RESULT_RAW",raw);state.complete_return_captured=true;state.complete_result_identity=U.identity(raw);state.phase="COMPLETE_RESULT_CAPTURED_BEFORE_REMOTE_STORAGE";saveState();}
 };
 state.receiver_calls=1;state.phase="RUNNING_UNIQUE_REMAINING79_STREAM_CONTINUATION";saveState();
 const actual=await receive(input,ctx,U,UTF8,J,parseJSON,scan,B,decoder,streamingSHA256,prior,io);
 requireTrue(context.load(prefix+"COMPLETE_RESULT_RAW")===actual.raw&&J.equal(U.identity(actual.raw),actual.identity),"complete raw return already captured exactly");
 const result=await persistFile("complete-host-result.json",actual.raw,{kind:"complete_original_host_result",complete_identity:actual.identity});
 state.result=result;state.phase="PASS_COMPLETE_ORIGINAL85_REPORTS_AND_METADATA_CONTINUATION_RECEIVED";state.original85_outcome=actual.result.status;saveState();
 const ioRaw=json({schema:"heptatorch.main3908.original85-host.complete-IO.v1",IO:state.IO,scope:"complete IO through result storage; this IO-file own final freeze is recorded in live final state"});
 const ioPin=await freeze(ready.output_prefix+"/complete-IO.json",ioRaw);
 const terminal={schema:"heptatorch.main3908.original85-host.complete-continuation-terminal.v1",status:state.phase,receiver_calls:1,original_receiver_reinvoked:false,prior_files_re_read:state.prior_file_reads,result,complete_IO:ioPin,START:startPin,files_captured:state.file_captures,maximum_live_original_file_bytes:state.maximum_live_file_bytes,complete_storage:state.storage,original_native_failure_reclassified:false,new_native_execution:false,new_Torch_execution:false,host_ZIP_TAR_received:false,full_native_qualification:false};
 const terminalRaw=json(terminal);context.store(prefix+"COMPLETE_TERMINAL_RAW",terminalRaw);
 const terminalPin=await freeze(ready.output_prefix+"/complete-terminal.json",terminalRaw);state.terminal=terminalPin;saveState();
 return{status:state.phase,START:startPin,result,complete_terminal:terminalPin,complete_IO:ioPin,receiver_calls:1,files:actual.result.counts,maximum_live_file_bytes:state.maximum_live_file_bytes,IO_count:state.IO.length,storage_paths:state.storage.length};
}catch(e){
 state.phase=state.complete_return_captured?"COMPLETE_RESULT_CAPTURED_STORAGE_FAILURE":"INCOMPLETE_ORIGINAL85_RECEIVER_FAILURE";
 state.error=rawError(e);saveState();context.store(prefix+"COMPLETE_FAILURE_RAW",json({schema:"heptatorch.main3908.original85-host.complete-continuation-failure.v1",state,has_pending_file:!!context.load(prefix+"PENDING_FILE"),has_pending_write:!!context.load(prefix+"PENDING_WRITE"),complete_result_already_captured:state.complete_return_captured,old_original_failure_reclassified:false}));
 if(typeof context.notify==="function")context.notify({phase:state.phase,receiver_calls:state.receiver_calls,file_captures:state.file_captures,complete_return_captured:state.complete_return_captured,error:state.error});
 throw e;
}
}