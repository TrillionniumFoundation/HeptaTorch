"use strict";
function createUnifiedTrainingFiniteReplay(U){
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const error=v=>v===null?{kind:"null"}:v===undefined?{kind:"undefined"}:v instanceof Error?{kind:"Error",name:v.name,message:v.message,stack:v.stack,complete_source_review_failure:v.complete_source_review_failure||null}:{kind:typeof v,value:v};
 let last=null,used=false;
 async function replay(F,readWholeSource,captureBeforeCompare){
  if(used)throw Error("one invocation per SOURCE replay factory");used=true;
  if(typeof readWholeSource!=="function"||typeof captureBeforeCompare!=="function")throw Error("whole-pin source reader and complete-before-equality capture callbacks required");
  const reads=[],B={},pending=new Map();let complete=null,expected=null;
  async function whole(p,label){
   if(pending.has(p.blob_sha))return pending.get(p.blob_sha);
   const slot=reads.length;reads.push({ordinal:slot,label,pin:p,status:"PENDING"});
   const promise=(async()=>{
    let raw;try{raw=await readWholeSource(p,label);}catch(v){reads[slot]={...reads[slot],status:"THREW",complete_throw:error(v)};throw v;}
    if(typeof raw!=="string"){reads[slot]={...reads[slot],status:"RETURNED_NON_STRING",complete_return:raw};throw Error("source reader must return whole UTF8 string");}
    const id=U.identity(raw);if(!same(id,p)){reads[slot]={...reads[slot],status:"IDENTITY_MISMATCH",actual:id,complete_utf8:raw};throw Error("whole source identity "+label);}
    B[p.blob_sha]=raw;reads[slot]={...reads[slot],status:"WHOLE_IDENTITY_VERIFIED"};return raw;
   })();pending.set(p.blob_sha,promise);return promise;
  }
  try{
   const program=await whole(F.program,"independent reviewer source"),inputRaw=await whole(F.input,"independent fixed input");
   expected=await whole(F.expected,"complete expected SOURCE result");
   const I=JSON.parse(inputRaw);
   await whole(I.author_input,"complete final author input");await whole(I.production_roster,"complete final64 roster");
   for(let first=0;first<I.required_sources.length;first+=4){
    const group=I.required_sources.slice(first,first+4);
    const all=await Promise.allSettled(group.map(p=>whole(p,p.label||p.path||p.blob_sha)));
    for(let i=0;i<all.length;i++)if(all[i].status==="rejected")throw all[i].reason;
   }
   const factory=new Function(program+";return createUnifiedTrainingFinitePeer;")();
   complete=factory(U).review(I,B);
   const raw=JSON.stringify(complete,null,2)+"\n";
   last={schema:"heptatorch.unified3960.finite-peer-before-equality.v1",scope:"SOURCE_ONLY",complete_original_return:complete,complete_return_identity:U.identity(raw),complete_read_roster:reads,expected:F.expected,equality_checked:false};
   await captureBeforeCompare(last);
   if(raw!==expected)throw Error("complete SOURCE return differs from expected");
   return{schema:"heptatorch.unified3960.finite-peer-fresh.v1",status:"PASS_FINITE_SOURCE_REPLAY",whole_reads:reads.length,whole_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),complete_read_roster:reads,complete_return_identity:U.identity(raw),expected:F.expected,complete_byte_equality:true,complete_original_return:complete,complete_original_return_captured_before_equality:true,actual_Python:false,actual_native:false,actual_Torch:false,refs_written:false};
  }catch(v){
   const failure={schema:"heptatorch.unified3960.finite-peer-failed.v1",scope:"SOURCE_ONLY",complete_throw:error(v),complete_read_roster:reads,complete_original_return:complete,expected:F.expected};
   last=failure;try{await captureBeforeCompare(failure);}catch(secondary){last={...failure,secondary_capture_throw:error(secondary)};}throw v;
  }
 }
 return Object.freeze({replay,snapshot:()=>last});
}
