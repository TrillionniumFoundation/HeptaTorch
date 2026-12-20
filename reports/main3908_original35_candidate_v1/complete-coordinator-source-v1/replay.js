async function replayCompleteMain3908Original35Source(packet,readBlobRawString,onEvent) {
 const fail=m=>{throw Error("complete original35 source replay: "+m);};
 if(packet.schema!=="heptatorch.main3908.original35.complete-coordinator-replay-input.v1"||typeof readBlobRawString!=="function")fail("fixed replay input");
 const seen=new Map(),reads=[];
 async function fetch(pin,role){
  if(!pin||!/^[0-9a-f]{40}$/.test(pin.blob_sha)||!/^[0-9a-f]{64}$/.test(pin.sha256)||!Number.isSafeInteger(pin.bytes))fail("complete pin "+role);
  if(seen.has(pin.blob_sha)){const v=seen.get(pin.blob_sha);if(v.pin.bytes!==pin.bytes||v.pin.sha256!==pin.sha256)fail("conflicting whole pin");return v.raw;}
  const raw=await readBlobRawString(pin.blob_sha);
  if(typeof raw!=="string")fail("complete raw string "+role);
  seen.set(pin.blob_sha,{raw,pin});reads.push({role,pin});return raw;
 }
 const names=["identity","utf8","git_identity"];
 const settled=await Promise.allSettled(names.map(n=>fetch(packet.utilities[n],"utility:"+n)));
 for(let i=0;i<settled.length;i++)if(settled[i].status!=="fulfilled")fail("utility "+names[i]+": "+String(settled[i].reason));
 const U=new Function(settled[0].value)();
 const UTF8=new Function(settled[1].value+"\nreturn createStrictUtf8;")()();
 const G=new Function("return ("+settled[2].value+");")()(UTF8);
 function verify(raw,pin,role){
  const v=U.identity(raw);if(v.bytes!==pin.bytes||v.sha256!==pin.sha256||G.gitBlob(UTF8.encode(raw))!==pin.blob_sha)fail("whole original bytes/SHA/Git "+role);
 }
 for(let i=0;i<names.length;i++)verify(settled[i].value,packet.utilities[names[i]],"utility:"+names[i]);
 async function read(pin,role){const raw=await fetch(pin,role);verify(raw,pin,role);return raw;}
 const program=await read(packet.reviewer,"complete_source_reviewer");
 const keys=packet.source_read_order;
 if(!Array.isArray(keys)||keys.length!==35||new Set(keys).size!==35||Object.keys(packet.complete_inputs).length!==35)fail("exact focused source roster");
 const sources={};
 for(let start=0;start<keys.length;start+=4){
  const batch=keys.slice(start,start+4),values=await Promise.allSettled(batch.map(name=>read(packet.complete_inputs[name],"source:"+name)));
  for(let i=0;i<values.length;i++){if(values[i].status!=="fulfilled")fail("source "+batch[i]+": "+String(values[i].reason));sources[batch[i]]={raw:values[i].value,pin:packet.complete_inputs[batch[i]]};}
 }
 if(onEvent)await onEvent({phase:"complete-focused-sources-read",files:keys.length,bytes:keys.reduce((s,k)=>s+packet.complete_inputs[k].bytes,0)});
 const reviewer=new Function(program+"\nreturn reviewCompleteOriginal35Coordinator;")();
 const result=reviewer(sources,U,UTF8,G),raw=JSON.stringify(result,null,2)+"\n";
 verify(raw,packet.complete_expected_result,"entire independently reproduced source review");
 const expected=await read(packet.complete_expected_result,"original_complete_review_result");
 if(raw!==expected)fail("entire source review result byte equality");
 if(onEvent)await onEvent({phase:"complete-source-replay-pass",checks:result.checks,result:U.identity(raw)});
 return {schema:"heptatorch.main3908.original35.complete-coordinator-fresh-replay.v1",
  status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",complete_input_reads:[...reads].sort((a,b)=>a.role.localeCompare(b.role)),
  unique_whole_blobs:seen.size,complete_input_bytes:[...seen.values()].reduce((s,v)=>s+v.pin.bytes,0),
  complete_review_result:result,complete_result_identity:U.identity(raw),
  original_complete_result_byte_equal:true,
  source_files_compiled_by_this_host:false,Python_executed:false,
  native_executed:false,Torch_executed:false,archive_decoded:false,
  runtime_qualification:"HOLD"};
}
