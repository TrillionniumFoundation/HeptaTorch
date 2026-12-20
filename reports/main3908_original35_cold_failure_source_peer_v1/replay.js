async function replayColdFailureSourcePeer(fixed,readBlob,capture){
"use strict";
if(typeof readBlob!=="function"||typeof capture!=="function")throw Error("complete read/capture functions required");
const raws=Object.create(null),reads=fixed.sources.map((r,i)=>({index:i,label:r.label,pin:r.pin,status:"PENDING"})),checks=[];
function need(ok,label){checks.push({label,status:ok?"PASS":"FAIL"});if(!ok)throw Error(label);}
const slotCount=4;
for(let start=0;start<fixed.sources.length;start+=slotCount){
 const indexes=Array.from({length:Math.min(slotCount,fixed.sources.length-start)},(_,j)=>start+j);
 const got=await Promise.allSettled(indexes.map(i=>readBlob(fixed.sources[i].pin.blob_sha)));
 for(let j=0;j<indexes.length;j++){const i=indexes[j],r=fixed.sources[i],v=got[j];
 if(v.status!=="fulfilled"){reads[i].status="READ_FAILED";reads[i].error=String(v.reason);capture({stage:"source-read-failure",complete_reads:reads,source:r});throw v.reason;}
 if(typeof v.value!=="string"){capture({stage:"source-read-nontext",complete_reads:reads,source:r,complete_response:v.value});throw Error("whole source must be raw UTF8");}
 raws[r.label]=v.value;reads[i].status="COMPLETE_UNVERIFIED";
 }}
const U=new Function(raws.identity)(),T=new Function("return ("+raws.utf8+");")()(),G=new Function("return ("+raws.git+");")()(T);
for(let i=0;i<fixed.sources.length;i++){const row=fixed.sources[i],raw=raws[row.label];need(JSON.stringify(U.identity(raw))===JSON.stringify({bytes:row.pin.bytes,sha256:row.pin.sha256}),"entire source "+row.label);need(G.gitBlob(T.encode(raw))===row.pin.blob_sha,"entire Git source "+row.label);reads[i].status="PASS";}
const I=JSON.parse(raws.author_input),O=JSON.parse(raws.author_result),Q=JSON.parse(raws.author_ready);
need(Object.keys(O.files).length===fixed.production.length,"all production bodies represented");
for(const row of fixed.production){need(raws[row.label]===O.files[row.path],"complete production readback "+row.path);}
const program=new Function("return ("+raws.reviewer+");")();
const value=program(I,O,Q,U,r=>G.gitBlob(T.encode(r))),raw=JSON.stringify(value,null,2)+"\n";
capture({stage:"complete-generated-before-comparison",complete_raw:raw,complete_reads:reads});
need(raw===raws.expected,"entire independent review output exact");
return {schema:"heptatorch.main3908.original35.cold-failure.independent-source-peer-fresh.v1",status:"PASS_COMPLETE_SOURCE_PEER_REPLAY_ONLY",complete_source_reads:reads,complete_source_count:reads.length,complete_source_bytes:fixed.sources.reduce((n,r)=>n+r.pin.bytes,0),replay_check_count:checks.length,complete_replay_checks:checks,complete_review_identity:U.identity(raw),complete_review_git: G.gitBlob(T.encode(raw)),review_check_count:value.check_count,complete_output_captured_before_comparison:true,actual_Python_or_archive_executed:false,original_job_logs_read:false,native_or_Torch_executed:false,source_files_modified:false};
}