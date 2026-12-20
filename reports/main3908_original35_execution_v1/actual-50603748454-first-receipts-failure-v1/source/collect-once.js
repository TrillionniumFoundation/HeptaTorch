async function collectOriginal35FirstFailureLog(input,io){
"use strict";
function need(v,s){if(!v)throw Error("original35 one-use log collection: "+s);}
const key="ORIGINAL35_FIRST_FAILURE_LOG_50603748454_156144303036";
need(input.schema==="heptatorch.original35.first-failure-log.input.v1"&&input.run===50603748454&&input.job===156144303036&&input.workflow===461051578&&input.attempt===1&&input.head==="7da930798817a655f956df803cf78e1d8d2bcb34","exact authorized original tuple");
need(input.authorization.kind==="explicit_Root_message"&&input.authorization.single_log_read===true&&input.no_prior_log_call_by_this_agent===true,"explicit single-read authority and pre-call history");
need(typeof io.read==="function"&&typeof io.invokeExactLogTool==="function"&&typeof io.get==="function"&&typeof io.set==="function","four exact read/capture interfaces");
need(io.get(key)===undefined,"one-use state is unused; any prior state consumes this attempt");
const sources={};for(const name of ["identity","utf8","git","json","capture"])sources[name]=await io.read(input.complete_sources[name]);
const U=new Function(sources.identity)(),T=new Function(sources.utf8+";return createStrictUtf8();")(),G=new Function("return ("+sources.git+");")()(T),parse=new Function(sources.json)();
function verify(raw,p){const id=U.identity(raw);need(typeof raw==="string"&&id.bytes===p.bytes&&id.sha256===p.sha256&&G.gitBlob(T.encode(raw))===p.blob_sha,"entire fixed input "+p.blob_sha);}
for(const[name,raw]of Object.entries(sources))verify(raw,input.complete_sources[name]);
const C=new Function(sources.capture+";return createDptrMetadataCaptureCodec;")()(U,parse);
const runRaw=await io.read(input.complete_run),jobsRaw=await io.read(input.complete_jobs),guardRaw=await io.read(input.complete_reservation);
verify(runRaw,input.complete_run);verify(jobsRaw,input.complete_jobs);verify(guardRaw,input.complete_reservation);
const run=parse(runRaw).value,jobs=parse(jobsRaw).value,job=jobs.jobs.find(j=>j.id===input.job),guard=parse(guardRaw).value;
need(run.id===input.run&&run.head_sha===input.head&&run.workflow_id===input.workflow&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure","complete run failure tuple");
need(jobs.total_count===1&&jobs.jobs.length===1&&job&&job.run_id===input.run&&job.head_sha===input.head&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="failure","complete sole failed job tuple");
const failures=job.steps.filter(s=>s.conclusion==="failure");
need(failures.length===2&&failures[0].number===8&&failures[0].name==="Complete original35 phase: receipts"&&failures[1].number===17,"exact first and later failed steps");
need(guard.schema==="heptatorch.original35.first-failure-log.one-use-reservation.v1"&&guard.run===input.run&&guard.job===input.job&&guard.head===input.head&&guard.attempt===1&&guard.original_log_calls_before_reservation===0&&guard.logical_attempt_reserved===1&&guard.treat_unknown_dispatch_as_consumed===true&&guard.actual_log_return===null,"whole durable one-use reservation has no successful-log fiction");
need(guard.complete_run.blob_sha===input.complete_run.blob_sha&&guard.complete_jobs.blob_sha===input.complete_jobs.blob_sha&&guard.complete_entry.blob_sha===input.complete_entry.blob_sha,"guard binds exact metadata and entry");
need(input.tool_request.repo_full_name==="TrillionniumFoundation/HeptaTorch"&&input.tool_request.job_id===input.job,"exact only allowed log-tool arguments");
const issued={schema:"heptatorch.original35.first-failure-log.issued-event.v1",state:"API_INVOCATION_ENTERED",complete_reservation:input.complete_reservation,complete_entry:input.complete_entry,complete_request:input.tool_request,attempt:1,read_repetition_forbidden:true};
io.set(key,issued);io.set(key+":issued",issued);
let returned=false,threw=false,value;
try{value=await io.invokeExactLogTool(input.tool_request);returned=true;}catch(error){value=error;threw=true;}
let errorView=null;
if(threw){
 if(value instanceof Error){const properties={};for(const name of Object.getOwnPropertyNames(value)){const d=Object.getOwnPropertyDescriptor(value,name);properties[name]=Object.prototype.hasOwnProperty.call(d,"value")?{kind:"data",value:d.value,writable:d.writable,enumerable:d.enumerable,configurable:d.configurable}:{kind:"accessor-not-invoked",get_source:d.get?String(d.get):null,set_source:d.set?String(d.set):null,enumerable:d.enumerable,configurable:d.configurable};}errorView={kind:"Error-instance",name:value.name,message:value.message,stack:value.stack,complete_own_properties:properties};}
 else errorView={kind:value===null?"null":typeof value,complete_thrown_value:value};
}
const complete={schema:"heptatorch.original35.first-failure-log.uninterpreted-capture.v1",complete_issued_event:issued,tool_returned:returned,tool_threw:threw,complete_original_tool_return:returned?value:null,complete_original_tool_throw:errorView,original_log_not_yet_interpreted:true,repeated_API_call:false,archive_or_payload_decoded:false,native_or_Torch_executed:false};
io.set(key+":complete-original-unencoded-record",complete);
const envelope=C.pack(complete),raw=C.render(envelope);
io.set(key+":complete-capture-envelope",envelope);io.set(key+":complete-capture-raw",raw);
io.set(key,{...issued,state:returned?"RETURN_CAPTURED_NOT_INTERPRETED":"THROW_CAPTURED_STOP_NO_RETRY",complete_capture_identity:U.identity(raw)});
return{schema:"heptatorch.original35.first-failure-log.capture-return.v1",status:returned?"RETURN_CAPTURED_PENDING_DURABLE_STORAGE_AND_INTERPRETATION":"THROW_CAPTURED_STOP_NO_RETRY",complete_capture_raw:raw,complete_capture_identity:U.identity(raw),complete_reservation:input.complete_reservation,logical_API_invocations:1,original_log_interpreted:false,refs_written:false};
}
