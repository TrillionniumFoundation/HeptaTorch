async function runObservableOriginalNative17ProjectedAudit(api,identity,utf8,driverRaw,inputRaw,receiptRaw,receiptIdentity){
 "use strict";
 if(api.load("old17:semantic-projection-started"))throw Error("original semantic audit already started; do not duplicate");
 const started=Date.now(),rows=[],prefix="reports/rankn_double_matmul17_window4_recovery_host_v1/actual-50390566698-v1/semantic-projection/";
 const start={schema:"heptatorch.native17.original-inner-audit.observable-start.v1",status:"STARTED_BEFORE_ORIGINAL_REVIEWER",started_UTC:new Date(started).toISOString(),complete_driver:identity(driverRaw),complete_input:identity(inputRaw),complete_transport_receipt:receiptIdentity,transport_reinvoked:false,native_reexecuted:false};
 api.store("old17:semantic-projection-started",start);
 async function freeze(label,raw){
  if(typeof raw!=="string")throw Error("complete audit text");
  const parts=[];let cursor=0;
  do{
   let end=Math.min(raw.length,cursor+900000);
   if(end<raw.length&&/[\uD800-\uDBFF]/.test(raw[end-1]))end--;
   while(utf8(raw.slice(cursor,end)).length>1048576){
    end=cursor+Math.floor((end-cursor)*0.8);
    if(end<raw.length&&/[\uD800-\uDBFF]/.test(raw[end-1]))end--;
   }
   const text=raw.slice(cursor,end),made=await api.create_blob(text),blob=made?.structuredContent?.sha;
   if(!/^[0-9a-f]{40}$/.test(blob??""))throw Error("audit immutable writer returned no complete blob SHA");
   const back=await api.fetch_blob(blob),readback=back?.structuredContent?.content;
   if(readback!==text){
    api.store("old17:semantic-projection-writer-failure",{label,blob,complete_expected:text,complete_received:readback??null,expected:identity(text),received:typeof readback==="string"?identity(readback):null});
    throw Error("audit complete immutable readback mismatch");
   }
   const row={path:prefix+label+".part-"+String(parts.length).padStart(3,"0")+".txt",blob,...identity(text),encoding:"utf-8",ordinal:parts.length,character_offset:cursor,character_end:end,whole_remote_readback:true};
   rows.push(row);parts.push(row);cursor=end;api.store("old17:semantic-projection-roster",rows);
  }while(cursor<raw.length);
  return {identity:identity(raw),parts,concatenation:"complete ordered UTF8 text, no inserted bytes",complete_readback:true};
 }
 const frozenStart=await freeze("observable-start.json",JSON.stringify(start,null,2)+"\n");
 api.notify({task:"old17 original inner-audit",status:"started",start:frozenStart.parts.map(x=>({blob:x.blob,bytes:x.bytes,sha256:x.sha256}))});
 let lastFiles=0;
 const io={read_blob:async sha=>{
   const r=await api.fetch_blob(sha);if(typeof r?.structuredContent?.content!=="string")throw Error("whole durable original part not received: "+sha);
   return r.structuredContent.content;
  },freeze_text:freeze,checkpoint:async s=>{
   api.store("old17:semantic-projection-progress",s);
   if(s.complete_files_read-lastFiles>=16){
    lastFiles=s.complete_files_read;
    const pin=await freeze("checkpoints/files-"+String(lastFiles).padStart(3,"0")+".json",JSON.stringify(s,null,2)+"\n");
    api.notify({task:"old17 original inner-audit",files:s.complete_files_read,parts:s.complete_parts_read,checkpoint:pin.parts[0].blob});
   }
  }};
 let result;
 try{result=await new Function("return ("+driverRaw+");")()(io,identity,inputRaw,receiptRaw,receiptIdentity);}
 catch(e){
  const f={schema:"heptatorch.native17.original-inner-audit.outer-failure.v1",status:"FAIL_REVIEWER_OR_LOADER",failure:{name:e.name,message:e.message,stack:String(e.stack??"")},complete_start:start,transport_receipt_unchanged:true,native_reexecuted:false,public_qualification:"HOLD"};
  const saved=await freeze("outer-failure.json",JSON.stringify(f,null,2)+"\n");result={failure:f,failure_saved:saved};
 }
 api.store("old17:semantic-projection-result",result);
 const done={status:result.result?.status??result.failure?.status,elapsed_ms:Date.now()-started,files_read:result.readback?.files_read??result.failure?.complete_successful_file_readbacks?.length??0,parts_read:result.readback?.parts_read??result.failure?.complete_received_parts??0,result_saved:result.result_saved??null,failure_saved:result.failure_saved??null,readback_saved:result.readback_saved??null,complete_frozen_rows:rows.length};
 api.store("old17:semantic-projection-finished",done);return done;
}