async function receiveCombined22FrozenOfficialOnce(io){
 const REPO="TrillionniumFoundation/HeptaTorch";
 const PINS={identity:{blob:"b941e0e007540b1c2e7e4badf2867f0d30449de3",bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},host:{blob:"3208e60cc6375da32551e5483ead37d13ebad8ab",bytes:39465,sha256:"337bbf7c885dfbc9ddf8a9c51b9b4fb974a697dcc1d3bfb7b09146778d639157"},input:{blob:"8f944303d25f397d71c90e06b9862be43bfefd4e",bytes:1455168,sha256:"502a5ec5c2d322d2120aeb0712c4100a5763bff050ce33eb0b9aa1568c18b843"}};
 function need(ok,m){if(!ok)throw Error("combined22 single official receive: "+m);}
 need(io&&["readBlob","createBlob","fetchOfficialRaw","fetchCompleteJobLog"].every(k=>typeof io[k]==="function"),"exact explicit readonly API and immutable-blob callbacks");
 const identityCode=await io.readBlob(PINS.identity.blob);
 const U=new Function(identityCode)(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function pinned(raw,pin){need(typeof raw==="string"&&same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole source "+pin.blob);}
 pinned(identityCode,PINS.identity);
 const reads=await Promise.allSettled([io.readBlob(PINS.host.blob),io.readBlob(PINS.input.blob)]);
 for(const r of reads)need(r.status==="fulfilled","complete fixed host source available");
 const code=reads[0].value,inputRaw=reads[1].value;pinned(code,PINS.host);pinned(inputRaw,PINS.input);
 const make=new Function(code+"\nreturn createCombined22OriginalReceiptStdoutHost;")(),host=make(JSON.parse(inputRaw),U);
 const stored=[];
 async function saveSmall(name,raw){
  const id=U.identity(raw);need(id.bytes<=2500000,"small immutable part");
  const out=await io.createBlob(raw);need(out&&typeof out.blob==="string"&&/^[0-9a-f]{40}$/.test(out.blob),"actual immutable blob SHA");
  const reread=await io.readBlob(out.blob);need(reread===raw&&same(U.identity(reread),id),"entire immutable byte readback");
  const saved={name,blob:out.blob,...id};if(io.onPartFrozen)await io.onPartFrozen(saved);return saved;
 }
 async function save(name,raw){
  need(typeof raw==="string","complete string for "+name);if(io.onRaw)await io.onRaw(name,raw);const whole=U.identity(raw),parts=[];
  for(let at=0,index=0;at<raw.length;index++){
   let end=Math.min(raw.length,at+800000);
   if(end<raw.length&&/[\uD800-\uDBFF]/.test(raw[end-1]))end--;
   const part=raw.slice(at,end);need(part.length>0,"progress at Unicode boundary");
   const pin=await saveSmall(name+".part-"+String(index).padStart(3,"0"),part);
   parts.push({ordinal:index,text_offset:at,text_length:part.length,...pin});at=end;
  }
  if(raw.length===0)parts.push({ordinal:0,text_offset:0,text_length:0,...await saveSmall(name+".part-000","")});
  const directory={schema:"heptatorch.complete-UTF8-ordered-parts.v1",name,whole,parts,complete_ordered_text_length:raw.length,compressed:false,truncated:false};
  const index=await saveSmall(name+".index.json",JSON.stringify(directory,null,2)+"\n");
  const row={name,whole,complete_ordered_parts:parts,index};stored.push(row);
  if(io.onFrozen)await io.onFrozen(row);return row;
 }
 const start={schema:"heptatorch.combined22.single-official-receive-start.v1",repository:REPO,run:50433232958,job:155611575510,attempt:1,head:"4490137b647faa0a4c87f9f4174b1e170593558b",workflow:459972910,complete_fixed_sources:PINS,actual_host_receive_calls:0,old_native_or_Torch_reexecuted:false,refs_modified:false};
 await save("start.json",JSON.stringify(start,null,2)+"\n");
 const urls={
  run_raw:"https://api.github.com/repos/"+REPO+"/actions/runs/50433232958",
  jobs_raw:"https://api.github.com/repos/"+REPO+"/actions/runs/50433232958/attempts/1/jobs?per_page=100",
  artifacts_raw:"https://api.github.com/repos/"+REPO+"/actions/runs/50433232958/artifacts?per_page=100"};
 const official=await Promise.allSettled(Object.entries(urls).map(async([name,url])=>({name,raw:await io.fetchOfficialRaw(url)})));
 const actual={};
 for(const r of official){need(r.status==="fulfilled","complete official response");need(typeof r.value.raw==="string","original HTTP response text");actual[r.value.name]=r.value.raw;await save(r.value.name+".json",r.value.raw);}
 const run=JSON.parse(actual.run_raw),jobs=JSON.parse(actual.jobs_raw);
 need(run.id===50433232958&&run.head_sha===start.head&&run.run_attempt===1&&run.workflow_id===459972910,"unchanged unique actual attempt identity");
 const job=jobs.jobs?.find(x=>x.id===155611575510);
 need(run.status==="completed"&&job?.status==="completed","terminal metadata before the only complete log GET or host receive");
 actual.job_log_raw=await io.fetchCompleteJobLog(155611575510);
 need(typeof actual.job_log_raw==="string","whole actual original decoded UTF8 log");
 await save("complete-job.log",actual.job_log_raw);
 let result;
 try{
  result=host.receive(actual);
 }catch(error){
  await save("strict-host-refusal.json",JSON.stringify({schema:"heptatorch.combined22.actual-strict-host-refusal.v1",status:"ACTUAL_HOST_REFUSAL_NOT_RECLASSIFIED",failure:{type:error?.name??"Error",message:String(error?.message??error),stack:error?.stack??null},complete_actual_inputs:Object.fromEntries(Object.entries(actual).map(([k,v])=>[k,U.identity(v)])),actual_host_receive_calls:1,original_application_reclassified:false,qualification:"HOLD"},null,2)+"\n");
  throw error;
 }
 const completeResult=JSON.stringify(result,null,2)+"\n";
 const output=await save("complete-host-result.json",completeResult);
 const final={schema:"heptatorch.combined22.single-official-receive-directory.v1",status:"COMPLETE_ACTUAL_HOST_RETURN_FROZEN",repository:REPO,run:50433232958,job:155611575510,attempt:1,head:start.head,complete_fixed_sources:PINS,complete_actual_input_identities:Object.fromEntries(Object.entries(actual).map(([k,v])=>[k,U.identity(v)])),complete_host_result:output,all_frozen_records:stored.slice(),actual_host_receive_calls:1,native_or_Torch_reexecuted:false,refs_modified:false,original_application_reclassified:false};
 const directory=await save("final-directory.json",JSON.stringify(final,null,2)+"\n");
 return {directory,complete_host_result:output,actual_host_receive_calls:1};
}
