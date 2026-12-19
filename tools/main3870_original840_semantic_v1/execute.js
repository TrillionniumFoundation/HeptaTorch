async function executeWide840StoredSemanticAdmission(args,authorization,mode){
"use strict";
function need(v,m){if(!v)throw Error("wide840 semantic executor: "+m);}
need(authorization==="ROOT_REVIEWED_WIDE840_SEMANTIC_ONLY_V1"&&["decode-and-persist","persist-captured-only"].includes(mode),"explicit root authorization and fixed mode");
need(args&&typeof args.inputRaw==="string"&&typeof args.readBlobRaw==="function"&&typeof args.createBlobRaw==="function"&&typeof args.loadState==="function"&&typeof args.saveState==="function","fixed complete IO and session interfaces");
const input=JSON.parse(args.inputRaw),U=new Function(input.complete_utilities.identity.raw)(),UTF8=new Function(input.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+input.complete_utilities.git_identity.raw+");")()(UTF8);
const prefix="wide840-semantic-actual-v1:reports/main3870_original840_semantic_v1/actual-50485801261-v1/",output="reports/main3870_original840_semantic_v1/actual-50485801261-v1";
need(input.session_prefix===prefix&&input.output_namespace===output&&input.required_authorization===authorization,"only the fixed new semantic namespace");
function whole(raw){return {blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)};}
function equalPin(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.blob_sha||a.blob_sha===b.blob_sha);}
need(equalPin(whole(args.inputRaw),args.inputPin),"whole actual input identity");
const get=args.loadState,put=args.saveState,key=prefix+"STATE";
let st=get(key),fresh=mode==="decode-and-persist";
if(fresh){need(st===undefined||st===null,"one explicit semantic decoder invocation; existing guard cannot restart");st={schema:"heptatorch.main3870.original840.durable-semantic-executor-state.v1",input:args.inputPin,authorization,output_namespace:output,stage:"GUARDED_BEFORE_PREPARATION",decoder_calls:0,complete_reports:[],captured_total_bytes:0,pending_raw_bytes:0,maximum_pending_raw_bytes:0,writes:{},IO:[],complete_storage_errors:[],progress_errors:[],output_blocked:false,complete_return:null,START:null};put(key,st);}
else{need(st&&equalPin(st.input,args.inputPin)&&st.decoder_calls===1&&st.complete_return,"only persist an already fully captured completed decoder return");}
function sync(){put(key,st);}
function err(e){return {name:String(e?.name||"Error"),message:String(e?.message||e),complete_stack:typeof e?.stack==="string"?e.stack:null,detail:e&&e.detail!==undefined?e.detail:null};}
async function bound(p,label){return await Promise.race([p,new Promise((_,reject)=>setTimeout(()=>reject(Error("45-second unresolved IO: "+label)),45000))]);}
function progress(label){if(typeof args.onProgress==="function"){try{args.onProgress({stage:st.stage,label,decoder_calls:st.decoder_calls,captured_reports:st.complete_reports.length,stored_reports:st.complete_reports.filter(r=>r.storage).length,captured_total_bytes:st.captured_total_bytes,pending_raw_bytes:st.pending_raw_bytes,output_blocked:st.output_blocked});}catch(e){st.progress_errors.push(err(e));sync();}}}
async function read(sha,label){
 need(typeof sha==="string"&&/^[0-9a-f]{40}$/.test(sha),"immutable Git read only");
 const io={ordinal:st.IO.length,operation:"READ",blob_sha:sha,label,state:"STARTED"};st.IO.push(io);sync();
 try{const raw=await bound(args.readBlobRaw(sha),label);need(typeof raw==="string","complete raw Git text");io.identity=U.identity(raw);need(Git.gitBlob(U.utf8(raw))===sha,"complete real Git readback SHA");io.state="COMPLETE";sync();return raw;}
 catch(e){io.state="READ_FAILED";io.complete_error=err(e);sync();throw e;}
}
async function ensure(raw,label){
 const pin=whole(raw),old=st.writes[pin.blob_sha];
 if(old){
  need(equalPin(old.pin,pin),"same immutable write identity");
  if(old.state==="COMPLETE_REMOTE_READBACK")return pin;
  need(mode==="persist-captured-only","unknown create is never retried during decoder");
  const recovered=await read(pin.blob_sha,"READ_ONLY_UNKNOWN_CREATE/"+label);need(recovered===raw&&equalPin(whole(recovered),pin),"resolve unknown create by exact whole remote content only");old.state="COMPLETE_REMOTE_READBACK";old.recovered_by_read_only=true;sync();return pin;
 }
 const row={pin,label,state:"CAPTURED_BEFORE_CREATE"};st.writes[pin.blob_sha]=row;put(prefix+"write-raw/"+pin.blob_sha,raw);sync();
 const io={ordinal:st.IO.length,operation:"CREATE",blob_sha:pin.blob_sha,label,identity:{bytes:pin.bytes,sha256:pin.sha256},state:"STARTED"};st.IO.push(io);row.state="CREATE_PENDING";sync();
 try{
  const made=await bound(args.createBlobRaw(raw),label);io.complete_response=made;
  const actual=typeof made==="string"?made:made?.structuredContent?.sha;need(actual===pin.blob_sha,"create returned exact expected Git identity");
  io.state="RETURNED_EXPECTED_SHA";row.state="REMOTE_READBACK_PENDING";sync();
  const got=await read(pin.blob_sha,"OUTPUT_READBACK/"+label);need(got===raw&&equalPin(whole(got),pin),"complete actual output remote raw readback");
  row.state="COMPLETE_REMOTE_READBACK";io.complete_remote_readback=true;put(prefix+"write-raw/"+pin.blob_sha,null);sync();return pin;
 }catch(e){io.state="UNKNOWN_OR_FAILED_CREATE_OR_READBACK";io.complete_error=err(e);row.state="STOPPED_REQUIRES_READ_ONLY_EXPECTED_SHA";row.complete_error=err(e);st.output_blocked=true;sync();throw e;}
}
async function saveText(raw,path){
 const identity=U.identity(raw);need(identity.bytes<=2097152,"one complete derived semantic report bound");
 const planKey=prefix+"storage-plan/"+path;let plan=get(planKey);
 if(plan&&plan.complete_persisted){need(equalPin(plan.whole,identity),"same already-persisted whole report");const indexRaw=await read(plan.index.blob_sha,"READ_ONLY_PERSISTED_INDEX/"+path);need(equalPin(whole(indexRaw),plan.index),"complete persisted index readback");const index=JSON.parse(indexRaw);need(equalPin(index.whole,identity)&&JSON.stringify(index.parts)===JSON.stringify(plan.parts),"same complete persisted part roster");let restored="";for(const p of plan.parts){const piece=await read(p.blob_sha,"READ_ONLY_PERSISTED_PART/"+path);need(equalPin(whole(piece),p),"complete persisted part");restored+=piece;}need(restored===raw,"complete persisted report raw equality");return{whole:identity,index:plan.index,index_path:output+"/"+path+"/index.json",parts:plan.parts};}
 if(!plan){
  const bytes=U.utf8(raw),parts=[];let at=0,index=0;
  while(at<bytes.length){let end=Math.min(bytes.length,at+675000);while(end<bytes.length&&(bytes[end]&192)===128)end--;need(end>at,"positive complete UTF8 storage range");const text=UTF8.decode(bytes.subarray(at,end));need(U.identity(text).bytes===end-at,"complete UTF8 range roundtrip");parts.push({index:index++,start:at,end_exclusive:end,raw:text,pin:whole(text)});at=end;}
  need(at===identity.bytes,"whole new report storage EOF");plan={path,whole:identity,parts};put(planKey,plan);
 }else need(equalPin(plan.whole,identity)&&plan.parts.map(p=>p.raw).join("")===raw,"complete captured report unchanged before persistence");
 const saved=[];
 for(const part of plan.parts){const pin=await ensure(part.raw,path+"/part-"+String(part.index).padStart(4,"0"));saved.push({index:part.index,start:part.start,end_exclusive:part.end_exclusive,...pin,path:output+"/"+path+"/part-"+String(part.index).padStart(4,"0")+".txt"});}
 const index={schema:"heptatorch.main3870.original840.complete-semantic-UTF8-parts.v1",path,whole:identity,maximum_part_bytes:675000,parts:saved,all_complete_parts_real_remotely_read_back:true,original_report_fields_not_truncated:true},indexRaw=JSON.stringify(index,null,2)+"\n",indexPin=await ensure(indexRaw,path+"/index");
 put(planKey,{path,whole:identity,parts:saved,complete_persisted:true,index:indexPin});
 return{whole:identity,index:indexPin,index_path:output+"/"+path+"/index.json",parts:saved};
}
function capture(event){
 need(event&&event.kind==="complete-semantic-report"&&event.ordinal===st.complete_reports.length&&typeof event.raw==="string","ordered complete synchronous report capture");
 const pin=whole(event.raw);need(equalPin(pin,event.identity)&&pin.blob_sha===event.expected_git_blob_sha&&pin.bytes<=2097152,"complete raw derived report before any IO");
 need(st.captured_total_bytes+pin.bytes<=67108864,"total complete derived report bound");
 const row={ordinal:event.ordinal,path:event.path,identity:{bytes:pin.bytes,sha256:pin.sha256},expected_git_blob_sha:pin.blob_sha,storage:null};
 put(prefix+"captured/"+row.ordinal,event.raw);st.complete_reports.push(row);st.captured_total_bytes+=pin.bytes;st.pending_raw_bytes+=pin.bytes;st.maximum_pending_raw_bytes=Math.max(st.maximum_pending_raw_bytes,st.pending_raw_bytes);sync();
}
async function drain(){
 if(st.output_blocked)return false;
 for(const row of st.complete_reports){if(row.storage)continue;const raw=get(prefix+"captured/"+row.ordinal);need(typeof raw==="string"&&equalPin(whole(raw),{...row.identity,blob_sha:row.expected_git_blob_sha}),"complete captured report available for output");
  row.storage=await saveText(raw,"reports/"+String(row.ordinal).padStart(4,"0")+"-"+row.path.replace(/\.json$/,""));put(prefix+"captured/"+row.ordinal,null);st.pending_raw_bytes-=row.identity.bytes;sync();
 }
 return true;
}
let E=null;
try{
 if(fresh){
  const prepRaw=await read(input.complete_preparation.blob_sha,"COMPLETE_PREPARATION_SOURCE");
  need(equalPin(whole(prepRaw),input.complete_preparation),"whole fixed preparation program");
  const prepare=new Function(prepRaw+"\nreturn prepareWide840StoredSemanticAdmission;")();
  E=await prepare(args.inputRaw,args.inputPin,sha=>read(sha,"FIXED_SOURCE_OR_STORED_METADATA"),"prepare-stored-read");
  st.stage="COMPLETE_METADATA_PREPARED_NO_ORIGINAL_FILES_READ";st.preparation=U.identity(E.P.canonical(E.preparation));sync();
  const start={schema:"heptatorch.main3870.original840.semantic-START.v1",authorization,input:args.inputPin,output_namespace:output,source_preparation:E.preparation,complete_original_result:input.complete_original_result.whole,complete_original_payload_index:input.complete_original_payload_index,original_run:input.original_run,decoder_calls_before_START:0,original_file_reads_before_START:0,one_stored_file_review_invocation_authorized:true,new_native_or_Torch_execution:false,output_capture_before_remote_IO:true,unknown_output_IO_never_retries_create:true,automatic_decoder_restart:false};
  const startRaw=E.P.canonical(start)+"\n";put(prefix+"START_RAW",startRaw);put(prefix+"START_EXPECTED",whole(startRaw));
  st.START=await saveText(startRaw,"START");st.stage="DURABLE_START_WHOLE_READ_BACK";sync();progress("START_DURABLE");
  E.outputCheckpoint=async function(point){
   put(prefix+"LAST_COMPLETE_CASE_BOUNDARY",point);
   if(!st.output_blocked){try{await drain();}catch(e){st.complete_storage_errors.push({stage:"BETWEEN_COMPLETE_CASES",point,...err(e)});st.output_blocked=true;sync();progress("OUTPUT_BLOCKED_CONTINUE_CAPTURE_ONLY");}}
   if(point.complete_cases>0&&point.complete_cases%16===0)progress("COMPLETE_CASES_"+point.complete_cases);
  };
  need(st.decoder_calls===0,"one decoder call after the actual durable START");st.decoder_calls=1;st.stage="READING_ORIGINAL840_STORED_FILES";sync();
  const returned=await E.reviewStored(E,sha=>read(sha,"UNCHANGED_STORED_READER_PART"),capture,authorization);
  put(prefix+"COMPLETE_RETURN",returned);st.complete_return=returned;st.stage="COMPLETE_RETURN_CAPTURED_BEFORE_FINAL_OUTPUT_IO";sync();progress("SEMANTIC_RETURN_CAPTURED");
 }else{
  st.output_blocked=false;st.stage="EXPLICIT_PERSIST_CAPTURED_ONLY_NO_DECODER";sync();
 }
 if(!st.output_blocked){
  try{await drain();}catch(e){st.complete_storage_errors.push({stage:"FINAL_CAPTURED_REPORT_PERSISTENCE",...err(e)});st.output_blocked=true;sync();}
 }
 if(st.output_blocked){
  st.stage="SEMANTIC_RETURN_CAPTURED_OUTPUT_IO_PENDING";sync();progress("CAPTURED_ONLY_STORAGE_HOLD");
  return {status:st.stage,decoder_calls:st.decoder_calls,complete_return:st.complete_return,complete_START:st.START,complete_captured_reports:st.complete_reports,complete_storage_errors:st.complete_storage_errors,session_prefix:prefix,persist_captured_only_required:true,new_decoder_permitted:false};
 }
 need(st.complete_return&&st.complete_reports.length>0&&st.complete_reports.every(r=>r.storage)&&st.pending_raw_bytes===0,"all complete captured semantic outputs durably restored");
 const terminal={schema:"heptatorch.main3870.original840.complete-semantic-durable-terminal.v1",status:"PASS_COMPLETE_CAPTURED_SEMANTIC_REPORT_STORAGE_ONLY",semantic_status:st.complete_return.status,complete_original_run:input.original_run,source:input.source,Owner_source:input.Owner_source,input:args.inputPin,complete_START:st.START,decoder_calls:st.decoder_calls,complete_return:st.complete_return,complete_semantic_reports:st.complete_reports,complete_storage_errors:st.complete_storage_errors,complete_IO_before_terminal:st.IO,complete_IO_after_terminal_kept_in_session_state:true,captured_total_bytes:st.captured_total_bytes,maximum_pending_raw_bytes:st.maximum_pending_raw_bytes,maximum_storage_part_bytes:675000,complete_reports_captured_before_output_IO:true,original840_reader_unchanged:true,original_ZIP_or_TAR_read:false,native_executed:false,Torch_executed:false,refs_mutated:false,automatic_decoder_retry:false,original_failures_preserved:true};
 const priorTerminalRaw=get(prefix+"COMPLETE_TERMINAL_RAW");
 const terminalRaw=typeof priorTerminalRaw==="string"?priorTerminalRaw:JSON.stringify(terminal,(k,v)=>typeof v==="bigint"?{exact_integer:v.toString()}:v,2)+"\n";
 if(typeof priorTerminalRaw==="string"){const prior=JSON.parse(priorTerminalRaw);need(prior.semantic_status===st.complete_return.status&&equalPin(prior.input,args.inputPin)&&prior.decoder_calls===1,"same complete terminal already captured before unknown IO");}else put(prefix+"COMPLETE_TERMINAL_RAW",terminalRaw);
 st.terminal=await saveText(terminalRaw,"complete-durable-terminal");st.stage="COMPLETE_ALL_SEMANTIC_OUTPUTS_DURABLE";sync();progress("COMPLETE");
 return {status:st.stage,semantic_status:st.complete_return.status,complete_terminal:st.terminal,complete_START:st.START,complete_return:st.complete_return,decoder_calls:st.decoder_calls,complete_report_count:st.complete_reports.length,complete_output_bytes:st.captured_total_bytes,session_prefix:prefix,final_IO_state_key:key,all_original_failures_preserved:true,new_native_executions:0,new_Torch_executions:0};
}catch(e){
 const failure={schema:"heptatorch.main3870.original840.semantic-executor-interruption.v1",status:"STOPPED_COMPLETE_EXECUTOR_ERROR",complete_error:err(e),stage:st.stage,decoder_calls:st.decoder_calls,complete_START:st.START,complete_return:st.complete_return,complete_captured_reports:st.complete_reports,complete_storage_errors:st.complete_storage_errors,complete_IO:st.IO,input:args.inputPin,automatic_decoder_restart:false,unknown_create_may_only_be_resolved_by_expected_SHA_read:true};
 put(prefix+"COMPLETE_EXECUTOR_ERROR",failure);st.stage="STOPPED_COMPLETE_EXECUTOR_ERROR";st.complete_executor_error=failure;sync();progress("STOPPED");
 return failure;
}
}
