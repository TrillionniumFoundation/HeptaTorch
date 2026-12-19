async function replayPublicTensorMulReluReady(ready,readBlobRawString){
 const U=new Function(ready.complete_identity_source)(),records=new Map(),cache=new Map();
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 async function get(pin,role){
  if(!records.has(pin.blob))records.set(pin.blob,{blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256,roles:[]});
  const record=records.get(pin.blob);if(record.bytes!==pin.bytes||record.sha256!==pin.sha256)throw Error("one immutable blob, one complete identity");
  if(!record.roles.includes(role))record.roles.push(role);
  if(!cache.has(pin.blob))cache.set(pin.blob,(async()=>{
   const raw=await readBlobRawString(pin.blob);if(typeof raw!=="string"||!same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}))throw Error("complete raw source readback "+role);
   return raw;})());
  return await cache.get(pin.blob);
 }
 async function all(values){const settled=await Promise.allSettled(values);for(const row of settled)if(row.status!=="fulfilled")throw row.reason;return settled.map(r=>r.value);}
 const [inputRaw,genRaw,sumRaw,reviewRaw,sumExpected,reviewExpected,historyRaw]=await all([
  get(ready.input,"complete source input"),get(ready.generator,"source generator"),get(ready.summarizer,"generation summarizer"),
  get(ready.reviewer,"finite source reviewer"),get(ready.generation_result,"complete generation result"),
  get(ready.review_result,"complete source review"),get(ready.history,"complete preparation history")]);
 const input=JSON.parse(inputRaw),history=JSON.parse(historyRaw);
 if(input.parent_commit!==ready.parent_commit||history.no_actual_Python_HIA_native_Torch_run_occurred!==true)throw Error("exact parent and source-only history");
 const moduleRows=await all(input.complete_HIA_module_inputs.map(async p=>[p.path,await get(p,"complete original HIA module "+p.path)]));
 const moduleSources=Object.fromEntries(moduleRows);
 const productionRows=await all(ready.production.map(async p=>[p.path,await get(p,"complete current production "+p.path)]));
 const production=Object.fromEntries(productionRows);
 const generated=new Function("return ("+genRaw+");")()(input,U);
 if(Object.keys(production).length!==18||!same(Object.keys(generated.complete_files).sort(),Object.keys(production).sort()))throw Error("exact eighteen production paths");
 for(const [path,raw]of Object.entries(production))if(generated.complete_files[path]!==raw)throw Error("whole generated production mismatch "+path);
 const summary=new Function("return ("+sumRaw+");")()(generated,U);
 if(JSON.stringify(summary,null,2)+"\n"!==sumExpected)throw Error("complete generation result mismatch");
 const reviewed=new Function("return ("+reviewRaw+");")()(input,generated,U,moduleSources);
 if(JSON.stringify(reviewed,null,2)+"\n"!==reviewExpected)throw Error("complete source review mismatch");
 const reads=[...records.values()].map(r=>({...r,roles:r.roles.sort(),whole_readback:true})).sort((a,b)=>a.blob.localeCompare(b.blob));
 return{schema:"heptatorch.public-tensor-mul-relu-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
  parent_commit:ready.parent_commit,source_checks:summary.actual_source_checks,finite_review_checks:reviewed.actual_source_checks,
  complete_generated_result:summary.whole_generated_result,complete_review:U.identity(reviewExpected),
  exact_production:ready.production,complete_received_unique_inputs:reads,
  original_baseline_cases_retained:8,original_autograd_cases_retained:16,added_cases:10,cases_per_side:26,
  actions_per_side:265,captures_per_side:142,refusals_per_side:[5,2,5,2],workflow_steps:57,
  actual_Python_executed:false,actual_HIA_or_native_executed:false,actual_Torch_executed:false,
  actual_new_runtime_qualification:"PENDING"};
}
