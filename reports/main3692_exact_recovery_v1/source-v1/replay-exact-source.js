function createExactMain3692Replay(catalog,readRaw,identity) {
 "use strict";
 const need=(ok,m)=>{if(!ok)throw Error("exact main recovery: "+m);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=x=>({bytes:x.bytes,sha256:x.sha256});
 async function read(row){need(row&&/^[0-9a-f]{40}$/.test(row.blob),"immutable blob locator");const raw=await readRaw(row.blob);need(typeof raw==="string"&&eq(identity(raw),pin(row)),"whole immutable input "+row.blob);return raw;}
 async function json(row){return JSON.parse(await read(row));}
 async function join(index){need(Array.isArray(index.parts)&&(index.schema==="heptatorch.joint3471.exact-recovered-source-parts.v1"?index.concatenation==="ordinal order without separators":index.encoding==="utf-8"),"whole original part contract");let out="",offset=0;for(const [i,row]of index.parts.entries()){need(row.ordinal===i&&row.offset===offset,"part ordinal/offset");const raw=await read(row);need(!/[^\x00-\x7f]/.test(raw),"complete ASCII source/report parts");out+=raw;offset+=row.bytes;}need(eq(identity(out),index.source||index.identity),"whole joined bytes");return out;}
 function instantiate(code,name){need(typeof code==="string","complete code "+name);return new Function(code+"\nreturn "+name+";")();}
 async function replay(onStage){
  need(catalog.schema==="heptatorch.main3692.completed-exact-recovery-publication.v1","publication schema");
  const names=["rmsprop3583","weighted3483","saved3595","common3670","common3675","mse3619","main3692"];
  need(eq(catalog.stages.map(x=>x.name),names),"original seven-stage order");
  const stages=Object.fromEntries(catalog.stages.map(x=>[x.name,x])),preps={};
  for(const name of names)preps[name]=await json(stages[name].preparation);
  const finalPrep=preps.main3692,parser=finalPrep.complete_original_parser,identityCode=finalPrep.complete_identity_code;
  for(const prep of Object.values(preps)){need((prep.complete_primitives||prep.complete_original_primitives||prep.complete_original_parser)===parser,"same full original parser");need((prep.complete_identity||prep.complete_identity_code)===identityCode,"same full original identity implementation");}
  const P=instantiate(parser,"makeRetainProductionReviewPrimitives")(identity);
  const utility=instantiate(finalPrep.complete_layer_utilities,"makeMainExactLayerRecovery");
  need(preps.common3675.complete_layer_utilities===finalPrep.complete_layer_utilities&&preps.mse3619.complete_layer_utilities===finalPrep.complete_layer_utilities,"entire shared layer utility");
  async function completed(name,result){
   const row=stages[name],index=await json(row.source_index);
   need(eq(index,row.complete_source_index),"complete frozen stage index");
   need(eq(identity(result.source),index.source),"fixed complete result "+name);
   const expected=name==="main3692"?catalog.main_report_parts_index.data.identity:(index.complete_report||index.actual_report);
   const reportRaw=JSON.stringify(result.report,null,2)+"\n";
   need(eq(identity(reportRaw),pin(expected)),"entire previously executed report equality "+name);
   if(onStage)await onStage({name,source:result.source,report:result.report,complete_report_raw:reportRaw,source_index:index});
   return result;
  }
  const jointIndex=await json(catalog.joint3471_parent.index);
  let joint=await join(jointIndex);
  need(eq(identity(joint),catalog.joint3471_parent.source),"fixed original joint3471");
  let rms=await completed("rmsprop3583",await instantiate(preps.rmsprop3583.complete_recovery_code,"buildRmspropExactChain")(joint,preps.rmsprop3583.complete_original_inputs,identity,P));
  const emitter=instantiate(preps.weighted3483.complete_port,"createWeighted3471EmitterRecovery")(identity);
  let weighted=await completed("weighted3483",await instantiate(preps.weighted3483.complete_whole_recovery,"buildWeighted3471ExactSource")(joint,preps.weighted3483.complete_original_inputs,identity,P,emitter));
  const weightedReportRaw=JSON.stringify(weighted.report,null,2)+"\n";
  const savedResult=await completed("saved3595",instantiate(preps.saved3595.complete_reconstruction_code,"recoverSaved3595")({joint3471:joint,weighted3483:weighted.source,rmsprop3583:rms.source},preps.saved3595.complete_source_inputs,weightedReportRaw,identity,P));
  const saved=savedResult.source;joint=null;rms=null;weighted=null;
  let core=await completed("common3670",await instantiate(preps.common3670.complete_recovery_code,"recoverCommon3670")(saved,preps.common3670.complete_source_inputs,preps.common3670.complete_actual_main_proof,identity,P));
  const common=await completed("common3675",await instantiate(preps.common3675.complete_recovery_code,"recoverCommon3675")(saved,core.source,core.models,preps.common3675.complete_original_inputs,preps.common3675.complete_actual_source_proof,preps.common3675.complete_small_emitter_code,preps.common3675.complete_small_emitter_inputs,identity,P,utility));core=null;
  const mse=await completed("mse3619",await instantiate(preps.mse3619.complete_recovery_code,"recoverMSE3619Chain")(saved,common.models,preps.mse3619.complete_original_inputs,preps.mse3619.complete_original_actual_main_proof,identity,P,utility));
  const inputRaw=await read(catalog.complete_original_353_source_custody);
  const inputs=instantiate(finalPrep.complete_input_restorer,"restoreMain353Inputs")(inputRaw,identity);
  const final=await completed("main3692",await instantiate(finalPrep.complete_recovery_code,"recoverMain3692Final")(saved,common.source,common.models,mse.source,mse.models,inputs,finalPrep.complete_actual_source_proof,identity,P,utility));
  return {source:final.source,report:final.report,execution:{hosted_JS:true,Python:false,HIA_VM:false,native:false,Torch:false}};
 }
 return {read,readJSON:json,join,replayExactSevenStages:replay};
}