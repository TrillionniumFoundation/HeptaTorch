async function receiveAndFreezeActualStreamedGateSuccess(programs, actual, publish, toolset, record, progress) {
"use strict";
const U=new Function(programs.complete_codec_packet.identity.source)();
const codec=new Function(programs.complete_codec_packet.codec.source)();
const json=new Function(programs.complete_strict_JSON_parser)();
const sha=new Function("return ("+programs.complete_streaming_SHA256+");")()();
const utf8=new Function("return ("+programs.complete_strict_UTF8+");")()();
const transport=new Function("return ("+programs.complete_original_transport_factory+");")();
const R=new Function("return ("+programs.complete_receiver+");")()(U,codec,json,sha,utf8,transport);
const prepared=R.prepare(actual);
record("prepared-plan",prepared.plan);
const planOrigin=await publish(prepared.planRaw,"success-complete-original-plan",U.identity,toolset,(k,v)=>record("publisher:"+k,v));
record("plan-origin",planOrigin);
const received=[],roster=[],unique=new Map();
for(const file of prepared.plan.complete_files){
 const decoded=R.decodeFile(prepared,file),pin=U.identity(decoded.raw);
 let origin=unique.get(pin.bytes+":"+pin.sha256);
 if(!origin){origin=await publish(decoded.raw,"success-original-report-"+received.length,U.identity,toolset,(k,v)=>record("publisher:"+k,v));unique.set(pin.bytes+":"+pin.sha256,origin);}
 const proof={...decoded.proof,origin};
 received.push(proof);
 roster.push({path:file.path,...origin});
 record("raw:"+file.path,decoded.raw);
 record("received:"+file.path,proof);
 record("complete-received-progress",roster);
 if(progress&&received.length%10===0)progress({complete_original_files:received.length,total:prepared.plan.complete_files.length,complete_raw_bytes:received.reduce((n,x)=>n+x.complete_identity.bytes,0)});
}
const receipt=R.finish(prepared,received);
const receiptRaw=JSON.stringify(receipt,null,2)+"\n";
const receiptOrigin=await publish(receiptRaw,"success-complete-transport-receipt",U.identity,toolset,(k,v)=>record("publisher:"+k,v));
const rosterRaw=JSON.stringify({schema:"heptatorch.streamed-linker.successful-original-report-roster.v1",run_id:50455917374,job_id:155684330402,head_sha:"6fe9c58becbc23c47ffcf5c085bc89b1b7512f70",files:roster,whole_files:roster.length,whole_bytes:roster.reduce((n,x)=>n+x.bytes,0),complete_original_bytes_preserved:true,native_or_Torch_executed:false},null,2)+"\n";
const rosterOrigin=await publish(rosterRaw,"success-complete-original-report-roster",U.identity,toolset,(k,v)=>record("publisher:"+k,v));
record("complete-receipt",receipt);record("complete-receipt-raw",receiptRaw);
record("complete-roster-raw",rosterRaw);record("complete-roster",roster);
record("complete-locators",{plan:planOrigin,receipt:receiptOrigin,roster:rosterOrigin});
return {plan:planOrigin,receipt:receiptOrigin,roster:rosterOrigin,complete_files:roster.length,complete_bytes:roster.reduce((n,x)=>n+x.bytes,0),checks:receipt.checks,original_native_outcome_reclassified:false,semantic_review_completed:false};
}
