async function replayFixedReceiptCollectionHostPreparation(ready,readBlobRawString,U){
 "use strict";
 const checks=[],need=(v,l)=>{if(!v)throw Error(l);checks.push({label:l,pass:true});},norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x,same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
 need(ready.schema==="heptatorch.fixed-receipt-collection.host-source-ready.v1"&&typeof readBlobRawString==="function","complete fixed source ready/immutable reader");
 const cache=new Map(),reads=new Map();
 const assert=(v,l)=>{if(!v)throw Error(l);};
 async function get(row){
  assert(row&&/^[0-9a-f]{40}$/.test(row.blob_sha)&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),"complete source locator");
  let raw=cache.get(row.blob_sha);if(raw===undefined){raw=await readBlobRawString(row.blob_sha);assert(typeof raw==="string","whole immutable UTF8 source");cache.set(row.blob_sha,raw);}
  assert(same(U.identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole source SHA256 "+row.blob_sha);reads.set(row.blob_sha,{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});return raw;
 }
 const input={complete_sources:{}},sourceNames=Object.keys(ready.source_review_inputs);
 for(let n=0;n<sourceNames.length;n+=2){
  const names=sourceNames.slice(n,n+2),results=await Promise.allSettled(names.map(async name=>({name,raw:await get(ready.source_review_inputs[name])})));
  for(const result of results){need(result.status==="fulfilled","complete independent source read");const v=result.value;input.complete_sources[v.name]={raw:v.raw,...ready.source_review_inputs[v.name]};}
 }
 const base={};for(const [key,row]of Object.entries(ready.unchanged_runtime_sources))base[key]=await get(row);
 const UTF8=new Function(base.utf8+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+base.git_identity+");")()(UTF8);
 for(const [blob,raw]of [...cache].sort((a,b)=>a[0].localeCompare(b[0])))need(Git.gitBlob(UTF8.encode(raw))===blob,"whole immutable source Git SHA1 "+blob);
 for(const key of ["window2","bool0"]){
  const pinput=JSON.parse(input.complete_sources[key+"-profile-input.json"].raw);
  for(const [name,row]of Object.entries(pinput.complete_sources))need(Git.gitBlob(UTF8.encode(row.raw))===row.blob_sha&&same(U.identity(row.raw),{bytes:row.bytes,sha256:row.sha256}),"entire nested original source "+key+"/"+name);
 }
 const reviewerRaw=await get(ready.source_reviewer),reviewer=new Function(reviewerRaw+"\nreturn reviewFixedReceiptCollectionHostSources;")(),sourceResult=reviewer(input,U);
 const expectedSource=await get(ready.expected_source_review);
 need(JSON.stringify(sourceResult,null,2)+"\n"===expectedSource,"entire final source-interface review byte equality");
 const executionInputs={};
 for(const key of ["window2","bool0"]){executionInputs[key]=JSON.parse(await get(ready.execution_inputs[key]));need(executionInputs[key].profile_id===key&&executionInputs[key].actual===null&&executionInputs[key].qualification==="HOLD_ACTUAL_COLLECTION","no actual execution inputs inferred "+key);}
 const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),fixed=Object.fromEntries(Object.entries(ready.unchanged_runtime_sources).map(([k,p])=>[k,pin3(p)]));
 for(const [k,name]of [["intake","collection-intake.js"],["official_custody","official-custody.js"],["original_bindings","original-body-bindings.js"],["ZIP_admission","ZIP-admission.js"]])fixed[k]=pin3(ready.source_review_inputs[name]);
 const wr=input.complete_sources["receive.js"].raw,marker=" const fixedDependencies=",start=wr.indexOf(marker),end=wr.indexOf(";\n for(const [name,p]",start);
 need(start>=0&&end>start&&same(JSON.parse(wr.slice(start+marker.length,end)),fixed),"all11 complete executable dependency pins hard-fixed in wrapper");
 for(const key of ["window2","bool0"])need(same(executionInputs[key].dependencies,{...fixed,profile:pin3(ready.source_review_inputs[key+"-profile.json"])}),"whole pending runtime dependencies "+key);
 const integrationRaw=await get(ready.integration_reviewer),integration=new Function(integrationRaw+"\nreturn reviewFixedReceiptHostPendingAndSink;")();
 const boolInput=JSON.parse(input.complete_sources["bool0-profile-input.json"].raw);
 const integrationResult=await integration({complete_wrapper_source:wr,complete_array_sink_source:base.array_sink,complete_original_prior_inventory:boolInput.complete_sources["original-failed-export-inventory.json"].raw,complete_pending_execution_inputs:executionInputs},U);
 need(JSON.stringify(integrationResult,null,2)+"\n"===await get(ready.expected_integration_review),"entire existing-metadata and pending-guard result byte equality");
 const inverseReceipts=[];
 for(const [name,row]of Object.entries(ready.complete_source_correction_ledgers)){
  const ledger=JSON.parse(await get(row)),before=ledger.complete_before,after=ledger.complete_after;
  need(typeof before==="string"&&typeof after==="string"&&same(U.identity(before),ledger.before)&&same(U.identity(after),ledger.after),"whole source correction endpoints "+name);
  let current=before;
  for(const edit of ledger.edits){need(current.indexOf(edit.before)===edit.offset&&current.indexOf(edit.before,edit.offset+1)<0,"one complete exact source correction "+name);current=current.slice(0,edit.offset)+edit.after+current.slice(edit.offset+edit.before.length);}
  need(current===after,"entire source correction forward "+name);
  for(const edit of [...ledger.edits].reverse()){need(current.slice(edit.offset,edit.offset+edit.after.length)===edit.after&&current.indexOf(edit.after)===edit.offset&&current.indexOf(edit.after,edit.offset+1)<0,"one exact whole inverse interval "+name);const global=current.replace(edit.after,edit.before),located=current.slice(0,edit.offset)+edit.before+current.slice(edit.offset+edit.after.length);need(global===located,"global and positioned inverse identical "+name);current=global;}
  need(current===before,"entire original source restored "+name);
  const target=name==="root_chunk_units"?"original-body-bindings.js":"receive.js";need(after===input.complete_sources[target].raw,"current production equals reviewed correction "+name);
  inverseReceipts.push({name,ledger:row,before:ledger.before,after:ledger.after,complete_forward:true,complete_global_inverse:true,complete_position_inverse:true});
 }
 for(const [blob,raw]of [...cache].sort((a,b)=>a[0].localeCompare(b[0])))need(Git.gitBlob(UTF8.encode(raw))===blob,"all final immutable source Git SHA1 "+blob);
 const completeReadbacks=[...reads.values()].sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha));
 return{schema:"heptatorch.fixed-receipt-collection.complete-preparation-replay.v1",status:"PASS_COMPLETE_SOURCE_PREPARATION_ONLY",checks:checks.length,complete_checks:checks,complete_unique_source_readbacks:completeReadbacks,complete_unique_source_count:completeReadbacks.length,complete_unique_source_bytes:completeReadbacks.reduce((n,p)=>n+p.bytes,0),complete_source_interface_review:sourceResult,complete_limited_integration_review:integrationResult,complete_source_correction_inverses:inverseReceipts,complete_pending_execution_inputs:executionInputs,actual_archive_received:false,old_generic_codec_controls_repeated:false,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false,qualification:"HOLD_ACTUAL_COLLECTION_AND_APPLICATION_SEMANTICS"};
}
