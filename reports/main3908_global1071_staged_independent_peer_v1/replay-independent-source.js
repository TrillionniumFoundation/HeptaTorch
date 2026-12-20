async function replayGlobal1071StagedIndependent(fixed,readWhole,onCapture){
"use strict";
const forbidden=new Set(["1fad490edb97c22e8ef2a64b1567a27fa24910b1","e7829f349ff1aa1c4ed24377e9afcbc27620d285","8f32be46bbfcb6ad42a15363959bf8fd1193297b"]),cache=new Map(),roster=[],checks=[];let U,git;
function capture(label,value){if(typeof onCapture==="function"){const result=onCapture(label,value);if(result!==undefined)throw Error("SOURCE fresh capture must be synchronous");}}
function need(v,label,detail=null){checks.push({ordinal:checks.length,label,pass:!!v,detail});if(!v){capture("complete-independent-fresh-failure",{complete_checks:checks.slice(),complete_read_roster:roster.slice()});throw Error("Global1071 independent fresh: "+label);}}
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
need(fixed?.schema==="Native.global1071.independent-replay-input.v1"&&fixed.actual_execute_calls===0&&fixed.original_prepare_reexecuted===false,"only saved SOURCE review replay, no original prepare/execute");
const bootstrap=await Promise.allSettled(["identity","git"].map(async name=>({name,raw:await readWhole(fixed.bootstrap[name],"fresh-bootstrap/"+name)})));
for(let i=0;i<bootstrap.length;i++)need(bootstrap[i].status==="fulfilled","whole bootstrap "+i);
U=new Function(bootstrap[0].value.raw)();const G=new Function("return ("+bootstrap[1].value.raw+");")();git=raw=>G(raw,U);
function exact(raw,p,label){const q=typeof raw==="string"?U.identity(raw):null;need(q&&q.bytes===p.bytes&&q.sha256===p.sha256&&git(raw)===p.blob_sha,"full immutable SOURCE "+label,{expected:id(p),actual:q});return raw;}
for(const item of bootstrap){const{name,raw}=item.value,p=fixed.bootstrap[name];exact(raw,p,"bootstrap/"+name);cache.set(p.blob_sha,raw);roster.push({ordinal:roster.length,label:"bootstrap/"+name,pin:id(p),complete:true,source_GET:true,cached:false});}
const permitted=new Map([fixed.program,fixed.input,fixed.expected_result,...Object.values(fixed.bootstrap)].map(p=>[p.blob_sha,id(p)]));
async function read(p,label){need(p&&!forbidden.has(p.blob_sha)&&permitted.has(p.blob_sha)&&JSON.stringify(id(p))===JSON.stringify(permitted.get(p.blob_sha)),"exact permitted SOURCE request "+label);const slot=roster.length,exists=cache.has(p.blob_sha);roster.push({ordinal:slot,label,pin:id(p),complete:false,source_GET:!exists,cached:exists});const raw=exists?cache.get(p.blob_sha):await readWhole(p,label);exact(raw,p,label);cache.set(p.blob_sha,raw);roster[slot]={ordinal:slot,label,pin:id(p),complete:true,source_GET:!exists,cached:exists};return raw;}
const start=await Promise.allSettled([read(fixed.program,"independent-program"),read(fixed.input,"independent-fixed-input")]);for(let i=0;i<start.length;i++)need(start[i].status==="fulfilled","full program/input "+i);
const rawProgram=start[0].value,input=JSON.parse(start[1].value);
need(input.schema==="Native.global1071.staged-independent-fixed.v1"&&input.actual_controller_execute_calls===0,"exact inactive independent input");
for(const p of input.complete_inputs){need(!forbidden.has(p.blob_sha),"no historical UNKNOWN source "+p.label);if(permitted.has(p.blob_sha))need(JSON.stringify(id(p))===JSON.stringify(permitted.get(p.blob_sha)),"one full identity per source object");permitted.set(p.blob_sha,id(p));}
let capturedResult=null;const execute=new Function("return ("+rawProgram+");")(),result=await execute(input,read,(label,value)=>{if(label==="complete-independent-SOURCE-result")capturedResult=value;else capture(label,value);});
const completeRaw=JSON.stringify(result,null,2)+"\n",observed={blob_sha:git(completeRaw),...U.identity(completeRaw)};
capture("complete-fresh-independent-SOURCE-output",{complete_raw:completeRaw,complete_identity:observed});
need(capturedResult===result,"complete independent return captured before comparison");
const expectedRaw=await read(fixed.expected_result,"expected-complete-independent-result");need(completeRaw===expectedRaw,"entire independent result is byte-equal");
need(result.scope.actual_recovery_executions===0&&result.scope.original_UNKNOWN_reads===0&&result.scope.STARTs===0&&result.scope.refs_written===0&&result.final_prepare.actual_execute===0,"all actual qualification boundaries remain inactive");
const receipt={schema:"Native.global1071.independent-fresh-replay-receipt.v1",status:"PASS_ENTIRE_INDEPENDENT_SOURCE_RESULT_EXACT",complete_program:fixed.program,complete_input:fixed.input,complete_expected_result:fixed.expected_result,complete_observed_result:observed,complete_output_byte_equal:true,independent_SOURCE_checks:result.checks,checks:checks.length,complete_checks:checks,complete_read_roster:roster,SOURCE_GETs:roster.filter(x=>x.source_GET).length,unique_SOURCE_blobs:new Set(roster.filter(x=>x.source_GET).map(x=>x.pin.blob_sha)).size,SOURCE_GET_bytes:roster.filter(x=>x.source_GET).reduce((n,x)=>n+x.pin.bytes,0),complete_cached_bootstrap_reads:roster.filter(x=>x.cached).length,original_prepare_reexecuted:false,author_SOURCE_suite_reexecuted:false,author_controls_reexecuted:false,actual_execute_calls:0,original_payload_or_joblog_reads:0,STARTs:0,refs_written:0,global_qualification:"HOLD"};
capture("complete-independent-fresh-receipt",receipt);return receipt;
}
