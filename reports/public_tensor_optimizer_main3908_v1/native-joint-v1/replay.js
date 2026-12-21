async function replayOptimizer3924Joint(input,readWhole,U,G,onCapture) {
 const checks=[],reads=[],cache=new Map();
 const need=(ok,label)=>{if(!ok){const error=Error(label);error.complete_checks=checks.slice();error.complete_source_reads=reads.slice();throw error;}checks.push({label,passed:true,scope:"SOURCE"});};
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const equal=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 function validate(p,label){
  need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)
   &&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=2000000,
   "exact bounded whole SOURCE locator "+label);
 }
 async function whole(p,label){
  validate(p,label);
  let raw;
  if(cache.has(p.blob_sha))raw=cache.get(p.blob_sha);
  else{raw=await readWhole(p);need(typeof raw==="string","whole UTF8 SOURCE return "+label);cache.set(p.blob_sha,raw);}
  need(equal(identity(raw),p),"whole original SOURCE identity "+label);
  reads.push({ordinal:reads.length,label,pin:{...p},identity:identity(raw)});
  return raw;
 }
 need(input.schema==="heptatorch.optimizer3924.joint-source-replay-input.v1","exact replay schema");
 need(input.actual_Python===false&&input.actual_native===false&&input.actual_Torch===false,"SOURCE-only replay boundary");
 const program=await whole(input.review_program,"review program");
 const fixedRaw=await whole(input.review_input,"complete review input");
 const expected=await whole(input.expected_result,"complete expected result");
 const fixed=JSON.parse(fixedRaw),seen=new Set();
 need(Array.isArray(input.ordered_complete_sources)&&input.ordered_complete_sources.length===79,"complete79 source objects");
 for(let i=0;i<input.ordered_complete_sources.length;i++){
  const p=input.ordered_complete_sources[i];validate(p,"source"+i);
  need(!seen.has(p.blob_sha),"unique complete source object "+i);seen.add(p.blob_sha);
 }
 for(let first=0;first<input.ordered_complete_sources.length;first+=4){
  const batch=input.ordered_complete_sources.slice(first,first+4);
  const settled=await Promise.allSettled(batch.map(p=>cache.has(p.blob_sha)?Promise.resolve(cache.get(p.blob_sha)):readWhole(p)));
  const failures=[];
  for(let i=0;i<batch.length;i++){
   const p=batch[i],answer=settled[i],ordinal=first+i;
   if(answer.status==="rejected"){failures.push({ordinal,pin:p,status:"REJECTED",reason:answer.reason});continue;}
   const raw=answer.value;
   if(typeof raw!=="string"||!equal(identity(raw),p)){failures.push({ordinal,pin:p,status:"WRONG_WHOLE_SOURCE",complete_return:raw});continue;}
   cache.set(p.blob_sha,raw);
   checks.push({label:"complete batch source "+ordinal,passed:true,scope:"SOURCE"});
   reads.push({ordinal:reads.length,label:"source "+ordinal,pin:{...p},identity:identity(raw)});
  }
  if(failures.length){
   const error=Error("complete SOURCE read batch refused; no reviewer execution");
   error.complete_failures=failures;error.complete_checks=checks.slice();error.complete_source_reads=reads.slice();
   throw error;
  }
 }
 const review=new Function(program+"\nreturn reviewOptimizer3924Joint;")();
 const result=await review(fixed,async p=>{
  validate(p,"review callback");
  need(cache.has(p.blob_sha)&&equal(identity(cache.get(p.blob_sha)),p),"review consumes exact previously whole-read SOURCE");
  return cache.get(p.blob_sha);
 },U,G);
 const resultRaw=JSON.stringify(result,null,2)+"\n";
 need(resultRaw===expected,"entire fresh result byte equality");
 need(result.actual_Python===false&&result.actual_native===false&&result.actual_Torch===false
  &&result.native_image===null&&result.full_Optimizer_qualified===false,"no actual qualification from SOURCE");
 if(onCapture)await onCapture({label:"complete-joint-source-result.json",raw:resultRaw});
 return {schema:"heptatorch.optimizer3924.joint-source-fresh.v1",
  status:"PASS_COMPLETE_JOINT_SOURCE_REPLAY_ONLY",complete_checks:checks,checks:checks.length,
  complete_source_reads:reads,distinct_objects:cache.size,
  complete_source_bytes:[...cache.values()].reduce((n,s)=>n+U.identity(s).bytes,0),
  complete_result:identity(resultRaw),expected_result:input.expected_result,
  original_review_checks:result.checks,whole_result_equal:true,
  actual_Python:false,actual_native:false,actual_Torch:false,actual_compiler:false,
  native_image:null,qualification_inherited:false,full_Optimizer_qualified:false,
  actual_calls:0,ref_writes:0};
}