"use strict";
function createUnifiedTrainingSourceReplayer(U,G){
 const retained={started:false,has_primary:false,primary:null,has_secondary_capture:false,secondary_capture:null,complete_inner:null,complete_outer:null};
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const norm=p=>{if(!p||typeof p.path!=="string"||!p.path||p.path.includes("..")||!/^[0-9a-f]{40}$/.test(p.blob_sha)||!/^[0-9a-f]{64}$/.test(p.sha256)||!Number.isSafeInteger(p.bytes)||p.bytes<=0||p.bytes>800000)throw Error("bounded complete SOURCE locator");return {path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};};
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 async function replay(fixed,readWhole,onCapture){
  if(retained.started)throw Error("fresh SOURCE replayer instance required");
  retained.started=true;
  const checks=[],reads=[],cache=new Map();
  const need=(v,label)=>{checks.push({label,passed:!!v,scope:"SOURCE_ONLY"});if(!v)throw Error("unified SOURCE replay: "+label);};
  const get=p=>{
   const pin=norm(p),hit=cache.get(pin.blob_sha);
   if(hit){if(!same(hit.pin,pin))throw Error("complete cached SOURCE pin mismatch");return hit.promise;}
   const ordinal=reads.length;reads.push({ordinal,pin,complete:false});const record={pin,promise:null};
   record.promise=(async()=>{
    try{const raw=await readWhole(pin);if(typeof raw!=="string"||!same(id(raw),pin))throw Error("whole SOURCE bytes mismatch "+pin.path);
     reads[ordinal]={ordinal,pin,complete:true};return raw;
    }catch(error){reads[ordinal]={ordinal,pin,complete:false,error:{name:error&&error.name||typeof error,message:error&&error.message||String(error),stack:error&&error.stack||null}};throw error;}
   })();cache.set(pin.blob_sha,record);return record.promise;
  };
  try{
   need(fixed.schema==="heptatorch.training-unified.fresh-source-replay-input.v1"&&fixed.scope==="SOURCE_ONLY","fixed SOURCE replay input");
   need(fixed.native_consumer_publication==="b35ecb8cdbad5131c16d47bcd8c4448603080f59"&&fixed.HIA_source_publication==="d9b366b2e3e14c6db4710030c27ae385fefd6ceb","published source identities do not grant execution qualification");
   const pins=[fixed.identity_helper,fixed.git_helper,fixed.reviewer,fixed.input,fixed.expected_result,fixed.production_roster];
   const settled=await Promise.allSettled(pins.map(get));let failed=null;
   for(let i=0;i<settled.length;i++){const v=settled[i];checks.push({label:"complete fixed entry "+pins[i].path,passed:v.status==="fulfilled",scope:"SOURCE_ONLY"});if(v.status!=="fulfilled"&&failed===null)failed={value:v.reason};}
   if(failed!==null)throw failed.value;
   const raw=settled.map(v=>v.value),localU=new Function(raw[0])(),localG=new Function("return ("+raw[1]+");")();
   need(same({blob_sha:localG(raw[3],localU),...localU.identity(raw[3])},fixed.input),"fresh unchanged identity helpers agree");
   const input=JSON.parse(raw[3]),roster=JSON.parse(raw[5]);
   need(roster.files===64&&roster.paths.length===64&&roster.paths.every(p=>p.before===null),"exact new64 production paths with no inherited active qualification");
   need(roster.paths.every((p,i)=>input.production_paths[i]===p.path),"entire ordered production roster matches source input");
   const invoke=new Function(raw[2]+";return reviewUnifiedTraining3960;")();
   const value=await invoke(input,localU,localG,get,async complete=>{
    retained.complete_inner=complete;
    if(onCapture)await onCapture("complete-source-review",complete);
   });
   need(typeof retained.complete_inner==="string"&&retained.complete_inner===raw[4],"complete captured inner result byte-equal expected");
   need(JSON.stringify(value)+"\n"===raw[4],"complete returned inner result byte-equal expected");
   need(value.status==="PASS_COMPLETE_FINITE_SOURCE_ONLY"&&value.checks===1688,"finite SOURCE review passes without native claims");
   for(const row of roster.paths)need(same(value.complete_production[row.path],row.after),"whole final production "+row.path);
   need(value.execution_scope.actual_CPython===false&&value.execution_scope.actual_native===false&&value.execution_scope.actual_Torch===false&&value.execution_scope.refs_written===false,"explicit SOURCE-only qualifications");
   const out={schema:"heptatorch.training-unified.fresh-source-replay-receipt.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_BYTE_EQUAL",complete_checks:checks,checks:checks.length,
    complete_reads:reads,whole_reads:reads.length,whole_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),complete_inner_result:id(retained.complete_inner),inner_checks:value.checks,
    production_paths:roster.files,source_roles:input.source_inputs.length,inner_unique_sources:value.unique_source_reads,expected_result_byte_equal:true,
    native_consumer_publication:fixed.native_consumer_publication,HIA_source_publication:fixed.HIA_source_publication,read_callback_fresh_transport_not_assumed:true,
    qualification:{actual_CPython:false,actual_native:false,actual_Torch:false,actual_HTTP:false,refs_written:false,old_image_qualification_transferred:false}};
   retained.complete_outer=JSON.stringify(out)+"\n";if(onCapture)await onCapture("complete-source-replay",retained.complete_outer);return out;
  }catch(error){
   retained.has_primary=true;retained.primary=error;
   const packet={schema:"heptatorch.training-unified.fresh-source-replay-failure.v1",complete_checks:checks,complete_reads:reads,
    error:{name:error&&error.name||typeof error,message:error&&error.message||String(error),stack:error&&error.stack||null},
    complete_inner:retained.complete_inner,complete_outer:retained.complete_outer,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
   if(onCapture)try{await onCapture("complete-source-replay-failure",JSON.stringify(packet)+"\n");}catch(secondary){retained.has_secondary_capture=true;retained.secondary_capture=secondary;}
   throw error;
  }
 }
 return Object.freeze({replay,inspect:()=>retained});
}
