async function replaySubIntegrationIndependentPeer(configRaw,readBlobRaw,U,G){
 "use strict";
 const config=JSON.parse(configRaw),reads=[],checks=[];
 function need(ok,label){checks.push({ordinal:checks.length,label,pass:!!ok});if(!ok)throw Error("Sub integration fresh replay: "+label);}
 function verify(raw,pin,label){
  need(typeof raw==="string",label+" whole string");
  const id=U.identity(raw);
  need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,label+" exact whole Git/bytes/SHA");
  return raw;
 }
 async function read(pin,label,slot){
  const raw=await readBlobRaw(pin);
  verify(raw,pin,label);
  reads[slot]={ordinal:slot,label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256,complete_read:true};
  return raw;
 }
 const program=await read(config.program,"independent complete reviewer",0);
 const inputRaw=await read(config.input,"complete fixed review input",1);
 const expectedRaw=await read(config.expected_result,"complete expected source result",2);
 const input=JSON.parse(inputRaw),unique=[],map=new Map();
 for(const row of input.sources){
  if(!map.has(row.blob_sha)){map.set(row.blob_sha,unique.length);unique.push(row);}
  else{
   const previous=unique[map.get(row.blob_sha)];
   need(previous.bytes===row.bytes&&previous.sha256===row.sha256,
    "repeated immutable blob has same full identity "+row.alias);
  }
 }
 const byBlob=new Map();
 for(let start=0;start<unique.length;start+=4){
  const batch=unique.slice(start,start+4);
  const settled=await Promise.allSettled(batch.map(row=>readBlobRaw(row)));
  for(let i=0;i<settled.length;i++){
   const r=settled[i];if(r.status!=="fulfilled")throw r.reason;
   const row=batch[i],slot=3+start+i;
   const raw=verify(r.value,row,row.alias);
   reads[slot]={ordinal:slot,label:row.alias,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256,complete_read:true};
   byBlob.set(row.blob_sha,raw);
  }
 }
 const sources={};
 for(const row of input.sources)sources[row.alias]=byBlob.get(row.blob_sha);
 need(Object.keys(sources).length===input.sources.length,"all complete named source inputs restored");
 const review=new Function("return ("+program+");")();
 const result=review(input,sources,U,G);
 const actualRaw=JSON.stringify(result,null,2)+"\n";
 need(actualRaw===expectedRaw,"complete independently recomputed result byte-equal to frozen expected");
 need(result.status==="PASS_COMPLETE_SUB_INTEGRATION_SOURCE_INTERFACES_ONLY"
  &&result.checks===1469,"exact independent finite SOURCE result");
 need(reads.length===3+unique.length&&reads.every((r,i)=>r&&r.ordinal===i),
  "complete read roster uses fixed source order, never network completion order");
 return {schema:"heptatorch.public.sub-integration-independent-fresh-replay.v1",
  status:"PASS_COMPLETE_FRESH_SUB_INTEGRATION_SOURCE_REVIEW_ONLY",
  complete_program:config.program,complete_input:config.input,complete_expected_result:config.expected_result,
  complete_actual_result_identity:U.identity(actualRaw),complete_actual_result:result,
  source_checks:result.checks,fresh_checks:checks.length,complete_fresh_checks:checks,
  complete_read_roster:reads,whole_reads:reads.length,total_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),
  complete_result_byte_equal:true,component_mathematics_reexecuted:false,
  CPython_executed:false,native_executed:false,Torch_executed:false,actual_payload_reads:0,
  original_job_log_reads:0,production_modified:false,refs_written:false};
}
