function createImportsRepairReplay(U) {
 const J=value=>JSON.stringify(value,null,2)+"\n";
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const original=[], reads=[], failures=[], bindings=[], cache=new Map();
 let entered=false, completed=false;
 function need(ok,message){if(!ok)throw new Error(message);}
 function error(e){if(e===null)return{type:"null"};if(e===undefined)return{type:"undefined"};if(e instanceof Error)return{type:"Error",name:e.name,message:e.message,stack:e.stack};return{type:typeof e,value:e};}
 function snapshot(){return{entered,completed,complete_originals:original.slice(),complete_body_read_roster:reads.slice(),complete_binding_roster:bindings.slice(),complete_failures:failures.slice(),actual_CPython:false,actual_native:false,actual_Torch:false};}
 async function replay(input,readWhole,captureOriginal) {
  need(!entered,"one SOURCE replay invocation per instance");
  need(typeof readWhole==="function"&&typeof captureOriginal==="function","explicit whole-read and complete-before-equality capture callbacks");
  entered=true;
  async function get(pin,role) {
   need(pin&&typeof pin.blob_sha==="string"&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&typeof pin.sha256==="string","complete pin "+role);
   const reused=cache.has(pin.blob_sha);
   let raw;
   if(reused)raw=cache.get(pin.blob_sha);
   else{
    try{raw=await readWhole(pin);}catch(e){failures.push({phase:"whole-read",role,pin,complete_error:error(e)});throw e;}
    need(typeof raw==="string","whole UTF8 source "+role);
    const actual=U.identity(raw);
    need(same(actual,pin),"whole identity "+role);
    reads.push({ordinal:reads.length,role,expected:pin,actual});
    cache.set(pin.blob_sha,raw);
   }
   need(same(U.identity(raw),pin),"complete binding "+role);
   bindings.push({ordinal:bindings.length,role,pin,cached_body_reuse:reused});
   return raw;
  }
  async function capture(phase,value) {
   const compact=phase==="complete_finite_review",raw=compact?JSON.stringify(value)+"\n":J(value),record={phase,classification:"SOURCE_ONLY",serialization:compact?"JSON.stringify(value)+LF":"JSON.stringify(value,null,2)+LF",original_utf8:raw,identity:U.identity(raw)};
   original.push(record);
   try{await captureOriginal(record);}catch(e){failures.push({phase:"capture-callback",original_phase:phase,complete_error:error(e)});throw e;}
   return raw;
  }
  async function completeParts(pin) {
   const m=JSON.parse(await get(pin,"complete-original-return-manifest"));
   need(m.encoding==="strict-UTF8"&&m.logical_aggregate_GET===false&&m.logical_whole_blob_CREATED===false,"physical-only original return");
   need(m.serialization==="JSON.stringify(value,null,2) + LF; complete original return before equality","fixed complete original serialization");
   let raw="",end=0;
   for(const p of m.complete_ordered_parts){
    need(p.ordinal===m.complete_ordered_parts.indexOf(p)&&p.start===end&&p.end===p.start+p.bytes&&p.bytes<=675000,"ordered bounded original part");
    raw+=await get(p,"complete-original-return-part-"+p.ordinal);end=p.end;
   }
   need(end===m.whole.bytes&&same(U.identity(raw),m.whole),"complete original return reconstruction");
   return raw;
  }
  try {
   const generatorRaw=await get(input.generator,"generator"),reviewerRaw=await get(input.reviewer,"reviewer");
   const I=JSON.parse(await get(input.fixed_input,"fixed-input")),raws={};
   for(const [role,pin]of Object.entries(I.sources)){
    if(pin.logical_only){need(role==="public_ledger"&&pin.reconstruct_from==="public_ledger_index","only declared logical ledger");continue;}
    raws[pin.blob_sha]=await get(pin,"fixed/"+role);
   }
   const ledger=I.sources.public_ledger,parts=Object.entries(I.sources).filter(([k])=>/^ledger_part_\d+$/.test(k)).map(([,p])=>p).sort((a,b)=>a.ordinal-b.ordinal);
   need(parts.length===5,"five complete original ledger parts");
   let logical="",offset=0;
   for(let n=0;n<parts.length;n++){const p=parts[n];need(p.ordinal===n&&p.offset===offset,"original ledger complete contiguous order");logical+=raws[p.blob_sha];offset+=p.bytes;}
   need(offset===ledger.bytes&&same(U.identity(logical),ledger),"complete original ledger reconstructed without aggregate GET");
   raws[ledger.blob_sha]=logical;
   const extra={};
   for(const [role,pin]of Object.entries(input.extra_sources))extra[pin.blob_sha]=await get(pin,"review-support/"+role);
   const G=new Function(generatorRaw+";return createImportsReportCascade;")()(U);
   const R=G.derive(I,raws);
   const actualDerivation=await capture("complete_derivation",R);
   const expectedDerivation=await completeParts(input.complete_derivation);
   need(actualDerivation===expectedDerivation,"complete derivation raw equality after original capture");
   const V=new Function(reviewerRaw+";return createImportsRepairReview;")()(U);
   const reviewed=V.review(I,R,raws,input.extra_sources,extra);
   const actualReview=await capture("complete_finite_review",reviewed);
   const expectedReview=await get(input.complete_review,"complete-expected-review");
   need(actualReview===expectedReview,"complete finite review raw equality after original capture");
   completed=true;
   return{schema:"heptatorch.imports-report-repair.fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",derivation_checks:R.checks.length,finite_review_checks:reviewed.check_count,complete_originals:original.slice(),complete_body_read_roster:reads.slice(),complete_binding_roster:bindings.slice(),complete_read_bytes:reads.reduce((n,r)=>n+r.actual.bytes,0),whole_raw_equality:true,actual_CPython:false,actual_native:false,actual_Torch:false};
  } catch(e) { failures.push({phase:"replay",complete_error:error(e)}); throw e; }
 }
 return{replay,snapshot};
}
