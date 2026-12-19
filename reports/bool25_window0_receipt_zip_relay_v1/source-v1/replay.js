async function replayBool0ReceiptZIPRelay(ready,readBlobRawString,U) {
 "use strict";
 const checks=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),cache=new Map(),audit=new Map();
 async function get(pin,label){
  need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete input pin "+label);
  let promise=cache.get(pin.blob_sha);
  if(!promise){promise=Promise.resolve().then(()=>readBlobRawString(pin.blob_sha));cache.set(pin.blob_sha,promise);}
  const raw=await promise;
  need(typeof raw==="string"&&same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole input identity "+label);
  const row=audit.get(pin.blob_sha)||{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256,labels:[]};
  if(!row.labels.includes(label))row.labels.push(label);
  audit.set(pin.blob_sha,row);
  return raw;
 }
 need(ready.schema==="heptatorch.bool25-window0-relay.ready.v1","exact Bool0 ready schema");
 const requests=[["input",ready.input],["generator",ready.generator],["source report",ready.result]];
 const settled=await Promise.allSettled(requests.map(async([label,pin])=>[label,await get(pin,label)]));
 const map={};for(const r of settled){need(r.status==="fulfilled","all complete assembly inputs received");if(r.status!=="fulfilled")throw r.reason;map[r.value[0]]=r.value[1];}
 const input=JSON.parse(map.input);
 const assemble=new Function(map.generator+"\nreturn assembleBool0ReceiptZIPRelay;")();
 const output=assemble(input,U);
 need(JSON.stringify(output.report,null,2)+"\n"===map["source report"],"entire254-check source report byte-for-byte replay");
 need(output.report.checks===254&&output.report.Python_executed===false&&output.report.actual_zip_received===false,"source-only actual preparation scope");
 need(ready.production_files.length===16&&Object.keys(output.complete_files).length===16,"complete16-file production population");
 need(new Set(ready.production_files.map(r=>r.name)).size===16&&new Set(ready.production_files.map(r=>r.path)).size===16,"no missing or repeated production rows");
 const received=await Promise.allSettled(ready.production_files.map(async row=>({row,raw:await get(row,"production:"+row.name)})));
 for(const item of received){
  need(item.status==="fulfilled","every complete production file received");if(item.status!=="fulfilled")throw item.reason;
  const {row,raw}=item.value;
  need(Object.hasOwn(output.complete_files,row.name)&&output.complete_files[row.name]===raw,"entire generated production bytes "+row.name);
 }
 need(ready.expected_original_receipt_members===209&&ready.original_global_failure_preserved===true,"exact successful Bool0 receipt with earlier global failure preserved");
 need(ready.actual_ZIP_received===false&&ready.Python_executed===false&&ready.native_executed===false,"no prepared result promoted to actual execution");
 need(ready.previous_saved6_profiles_unchanged===true&&ready.independent_transport_partitions===2,"previous Saved6 profiles unchanged and explicit new Bool0 transport profile");
 const rows=[...audit.values()].map(r=>({...r,labels:r.labels.sort()})).sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha));
 return{schema:"heptatorch.bool25-window0-relay.fresh-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
  checks:checks.length,complete_checks:checks.slice().sort((a,b)=>a.label<b.label?-1:a.label>b.label?1:0),source_checks:output.report.checks,
  complete_original_source_result:U.identity(map["source report"]),
  complete_received_unique_inputs:rows,unique_blobs:rows.length,complete_unique_input_bytes:rows.reduce((n,r)=>n+r.bytes,0),
  complete_production_files:ready.production_files.map(r=>({name:r.name,path:r.path,blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256})),
  actual_ZIP_received:false,Python_executed:false,native_executed:false,Torch_executed:false,
  archived_code_executed:false,refs_written:false,qualification:"HOLD_ACTUAL_FIXED_RECEIPT_AND_HOST_ADMISSION"};
}