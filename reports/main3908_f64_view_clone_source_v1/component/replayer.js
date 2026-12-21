"use strict";
function createF64ViewCloneReplay(U){
 async function replay(I,phase,readBlobRawString,captureOriginal){
  const checks=[],reads=[],cache=new Map();
  function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
  function same(a,b){return a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
  async function read(p,label){
   need(p&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[a-f0-9]{64}$/.test(p.sha256),"complete pin "+label);
   const slot=reads.length;reads.push({label,pin:p,status:"REQUESTED"});
   if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha);need(same(U.identity(raw),p),"cached complete identity "+label);reads[slot]={label,pin:p,status:"REUSED_COMPLETE_SOURCE"};return raw;}
   let raw;try{raw=await readBlobRawString(p.blob_sha);}catch(e){reads[slot]={label,pin:p,status:"READ_THROWN"};throw e;}
   need(typeof raw==="string"&&same(U.identity(raw),p),"whole raw identity "+label);cache.set(p.blob_sha,raw);reads[slot]={label,pin:p,status:"WHOLE_VERIFIED_SOURCE"};return raw;
  }
  async function joined(pin,label){
   const M=JSON.parse(await read(pin,label+"/manifest"));need(M.schema==="heptatorch.complete-text-parts.v1"&&M.encoding==="utf-8"&&M.aggregate_created===false,"explicit physical parts "+label);
   const chunks=[];for(let i=0;i<M.parts.length;i++){const p=M.parts[i];need(p.ordinal===i,"ordered exact part "+label+"/"+i);chunks.push(await read(p,label+"/part"+i));}
   const raw=chunks.join("");need(same(U.identity(raw),M.whole_identity),"complete reconstructed whole "+label);return raw;
  }
  need(I.schema==="heptatorch.f64-view-clone-reuse.replay-input.v1"&&I.actual_execution_allowed===false,"SOURCE-only replayer input");
  need(typeof readBlobRawString==="function"&&typeof captureOriginal==="function","whole reader and mandatory original capture");
  need(["derive","SSA0","SSA1","SSA2","SSA3"].includes(phase),"explicit bounded phase");
  let original,result;
  try{
   if(phase==="derive"){
    const inputRaw=await read(I.component_input,"component input"),C=JSON.parse(inputRaw);
    need(C.main_ref==="d0256238ad1bfcdb74e3a1b572975f4e2e4bc780"&&C.finite_parent_publication==="52b908cb27bd42928312982387f6b16f38fb5e3e","exact fixed main and current finite parent");
    const planParts=[];for(let i=0;i<C.parent_plan.length;i++)planParts.push(await read(C.parent_plan[i],"complete parent plan part "+i));
    const planRaw=planParts.join("");need(same(U.identity(planRaw),C.parent_plan_logical),"complete exact parent plan");const P=JSON.parse(planRaw);
    const toolsRaw=await read(C.source_tools,"original complete source tools"),program=await read(I.generator,"complete component generator"),raws={};
    for(const p of C.main_sources)raws[p.path]=await read(p,"whole fixed main/"+p.path);
    for(const p of C.parent_units)raws[p.path]=await read(p,"whole parent/"+p.path);
    const T=new Function(toolsRaw+";return createStateCopySourceTools;")()(U);
    result=new Function(program+";return createF64ViewCloneReuse;")()(U,T).derive(C,P,raws);
    original=JSON.stringify(result,null,2)+"\n";
    await captureOriginal({phase,kind:"COMPLETE_ORIGINAL_RETURN_BEFORE_EQUALITY",raw:original});
    const expected=await joined(I.expected_component,"expected component");
    need(original===expected,"whole original component return exact");
   }else{
    const phaseNumber=Number(phase.slice(3)),componentRaw=await joined(I.expected_component,"fixed complete component"),C=JSON.parse(componentRaw);
    const program=await read(I.SSA_reviewer,"complete SSA reviewer"),all={};
    for(const r of C.complete_changes)all[r.name]=r.after;for(const r of C.complete_new_functions)all[r.name]=r.body;
    need(JSON.stringify(Object.keys(all))===JSON.stringify(C.complete_body_order),"complete fixed candidate function order");
    const chosen=Object.fromEntries(Object.keys(all).slice(phaseNumber*10,(phaseNumber+1)*10).map(n=>[n,all[n]]));
    result=new Function(program+";return createF64ViewCloneSSAReviewer;")()(U).run(chosen,C.complete_call_headers);
    original=JSON.stringify(result,null,2)+"\n";
    await captureOriginal({phase,kind:"COMPLETE_ORIGINAL_RETURN_BEFORE_EQUALITY",raw:original});
    const expected=await joined(I.expected_SSA[phaseNumber],"expected "+phase);
    need(original===expected,"whole original SSA return exact "+phase);
   }
  }catch(e){
   const complete={phase,kind:"COMPLETE_SOURCE_FAILURE",error:e===undefined?{kind:"undefined"}:e===null?{kind:"null"}:e instanceof Error?{kind:"Error",name:e.name,message:e.message,stack:e.stack}:{kind:typeof e,value:e},complete_partial_result:e?.complete_partial_result??null,complete_checks:checks,complete_reads:reads,original_return_before_equality:original??null};
   try{await captureOriginal(complete);}catch(secondary){if(e&&typeof e==="object")e.capture_secondary=secondary;}
   throw e;
  }
  return{schema:"heptatorch.f64-view-clone-reuse.bounded-replay-result.v1",status:"PASS_COMPLETE_SOURCE_REPLAY",phase,original_result_identity:U.identity(original),original_check_count:result.checks,original_functions:result.functions??result.changed_count+result.new_count,checks:checks.length,complete_checks:checks,complete_read_roster:reads,actual_CPython:false,actual_native:false,actual_Torch:false,placement_qualified:false,full_F64_DAG_qualified:false};
 }
 return{replay};
}
