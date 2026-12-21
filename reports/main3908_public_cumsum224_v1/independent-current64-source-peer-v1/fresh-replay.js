async function replayCumsum224FinitePeer(I,readWholeRaw,captureBeforeEquality){
"use strict";
if(typeof readWholeRaw!=="function"||typeof captureBeforeEquality!=="function")throw new TypeError("whole immutable reader and pre-equality capture callback required");
const roster=[],captures=[],checks=[];let sequence=0;
const snapshot=()=>({complete_read_roster:roster.slice(),complete_capture_events:captures.slice(),complete_replay_checks:checks.slice()});
replayCumsum224FinitePeer.snapshot=snapshot;
function need(v,label){checks.push({i:checks.length+1,label,pass:!!v});if(!v)throw new Error("cumsum224 finite peer replay: "+label);}
function error(e){if(e===undefined)return {type:"undefined"};if(e===null)return {type:"null"};if(e instanceof Error)return {type:"Error",name:e.name,message:e.message,stack:e.stack,complete_checks:e.complete_checks||null,complete_function_findings:e.complete_function_findings||null};return {type:typeof e,value:e};}
async function read(pin,role){
 const slot=roster.length;roster.push({i:slot+1,role,pin,status:"PENDING"});
 try{const raw=await readWholeRaw(pin);if(typeof raw!=="string")throw new TypeError("whole source must be complete string");roster[slot]={i:slot+1,role,pin,status:"COMPLETE_RAW_RETURN",raw_bytes_verified:false};return raw;}
 catch(e){roster[slot]={i:slot+1,role,pin,status:"THREW",complete_error:error(e)};throw e;}
}
async function capture(event){
 const row={sequence:++sequence,...event};captures.push(row);
 await captureBeforeEquality(row,snapshot());
}
let U,G,identity;
try{
 need(I.schema==="heptatorch.cumsum224.finite-peer-replay-input.v1"&&I.scope==="SOURCE_ONLY","fixed replay schema and scope");
 const identityRaw=await read(I.identity_helper,"identity_helper"),gitRaw=await read(I.git_helper,"git_helper");
 U=new Function(identityRaw)();G=new Function(gitRaw+";return gitBlobSha;")();
 identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 function bind(raw,pin,label){const got=identity(raw);need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,label);return got;}
 bind(identityRaw,I.identity_helper,"whole identity helper");bind(gitRaw,I.git_helper,"whole Git helper");
 const program=await read(I.program,"independent_reviewer");bind(program,I.program,"whole independent reviewer");
 const inputRaw=await read(I.input,"fixed_peer_input");bind(inputRaw,I.input,"whole fixed peer input");const input=JSON.parse(inputRaw),sources={};
 for(const pin of input.physical_sources){const raw=await read(pin,"physical_source_"+pin.blob_sha);bind(raw,pin,"whole physical source "+pin.blob_sha);sources[pin.blob_sha]=raw;roster[roster.length-1].raw_bytes_verified=true;}
 need(input.physical_sources.length===87&&Object.keys(sources).length===87,"all87 unique complete physical sources");
 const fn=new Function(program+";return reviewCumsum224FiniteSource;")();
 let original;
 try{original=fn(input,sources,U,G);}
 catch(e){await capture({phase:"independent_review",kind:"throw",complete_error:error(e),comparison_started:false});throw e;}
 const originalRaw=JSON.stringify(original,null,2)+"\n";
 await capture({phase:"independent_review",kind:"return",complete_original_return:original,complete_original_raw:originalRaw,identity:identity(originalRaw),comparison_started:false});
 const expected=await read(I.expected,"expected_complete_peer_result");bind(expected,I.expected,"whole expected peer result");
 need(originalRaw===expected,"complete original result byte-for-byte equality after capture");
 need(original.checks_count===1790&&original.status==="PASS_FINITE_SOURCE_NO_CONFIRMED_PRODUCTION_BLOCKER","finite1790 complete result");
 need(original.scope.CPython_executed===false&&original.scope.native_executed===false&&original.scope.Torch_executed===false&&original.scope.refs_written===false,"SOURCE and actual scope remains separate");
 return {schema:"heptatorch.cumsum224.finite-peer-fresh-replay.v1",status:"PASS_COMPLETE_FINITE_SOURCE_REPLAY",independent_checks:original.checks_count,whole_result:identity(originalRaw),whole_result_equal:true,complete_original_return_captured_before_expected_read:true,complete_read_roster:roster,complete_replay_checks:checks,source_reads:roster.length,physical_sources:87,CPython_executed:false,native_executed:false,Torch_executed:false,old_log_or_payload_read:false,refs_written:false};
}catch(e){
 const record={phase:"replay",kind:"throw",complete_error:error(e),complete_read_roster:roster.slice(),comparison_status:"failed_or_not_reached"};
 try{await capture(record);}catch(secondary){captures.push({sequence:++sequence,phase:"capture_callback",kind:"throw",complete_error:error(secondary),original_error_preserved:error(e)});}
 throw e;
}
}
