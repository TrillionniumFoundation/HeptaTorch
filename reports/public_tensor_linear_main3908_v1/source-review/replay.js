async function replayLinear3924SourcePhase(I,phaseName,readRaw,capture){
"use strict";
if(!I||I.schema!=="heptatorch.linear3924.bounded-author-replay-input.v1"||I.source_only!==true||typeof readRaw!=="function"||typeof capture!=="function")throw Error("exact source input, whole reader and capture callback required");
const phase=I.phases.find(x=>x.name===phaseName);
if(!phase||!["composition","native_interfaces","consumers"].includes(phaseName)||I.read_concurrency!==3)throw Error("one fixed bounded SOURCE phase");
const rawById=new Map(),reads=new Array(phase.physical_sources.length);
if(new Set(phase.physical_sources.map(x=>x.id)).size!==phase.physical_sources.length)throw Error("unique physical sources");
for(let at=0;at<phase.physical_sources.length;at+=3){
 const batch=phase.physical_sources.slice(at,at+3);
 const settled=await Promise.allSettled(batch.map(async(p,j)=>{
  const raw=await readRaw({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},"Linear3924/"+phaseName+"/"+p.id);
  if(typeof raw!=="string")throw Error("complete whole SOURCE string required");
  rawById.set(p.id,raw);reads[at+j]={ordinal:at+j,...p};return p.id;
 }));
 for(let j=0;j<settled.length;j++)if(settled[j].status!=="fulfilled"){
  const e=settled[j].reason;
  await capture({schema:"heptatorch.linear3924.source-read-failure.v1",phase:phaseName,failed_pin:batch[j],completed_read_roster:reads.filter(Boolean),error:e===undefined?{type:"undefined"}:e===null?{type:"null"}:e instanceof Error?{type:"Error",name:e.name,message:e.message,stack:e.stack}:{type:typeof e,value:e},actual_native:false});
  throw e;
 }
}
const R={};for(const b of phase.ordered_bindings){if(Object.prototype.hasOwnProperty.call(R,b.role)||!rawById.has(b.id))throw Error("fixed complete role binding");R[b.role]=rawById.get(b.id);}
const U=new Function(R.$identity)(),T=new Function(R.$utf8+";return createStrictUtf8;")()(),H=new Function(R.$git+";return gitBlobSha;")();
const id=raw=>{const b=T.encode(raw);return {blob_sha:H(b,U),...U.identity(b)};};
for(const p of phase.physical_sources){const got=id(rawById.get(p.id));if(got.blob_sha!==p.blob_sha||got.bytes!==p.bytes||got.sha256!==p.sha256)throw Error("whole immutable SOURCE identity "+p.id);}
const C=new Function(R.$common+";return linearSourceReviewTools;")()(U,T,H),review=new Function(R.$program+";return "+phase.entry+";")();
const priorCaptures=[];let value;
try{value={status:"RETURN",complete_value:review(R,C,U,x=>priorCaptures.push(x))};}
catch(e){value={status:"THROW",error:e===undefined?{type:"undefined"}:e===null?{type:"null"}:e instanceof Error?{type:"Error",name:e.name,message:e.message,stack:e.stack}:{type:typeof e,value:e},complete_checks:e?.complete_SOURCE_checks??null};}
const raw=JSON.stringify(value,null,2)+"\n";
const fullCapture={schema:"heptatorch.linear3924.complete-phase-before-equality.v1",phase:phaseName,complete_read_roster:reads,whole_sources:reads.length,source_bytes:reads.reduce((n,x)=>n+x.bytes,0),complete_precomparison_generation_captures:priorCaptures,complete_result:raw,result_identity:id(raw),actual_CPython:false,actual_native:false,actual_Torch:false};
await capture(fullCapture);
if(value.status!=="RETURN")throw Error("SOURCE review failed; whole original result already captured");
if(raw!==R.$expected)throw Error("complete SOURCE output mismatch; full original result already captured");
return {schema:"heptatorch.linear3924.complete-fresh-source-phase.v1",phase:phaseName,status:"PASS_COMPLETE_SOURCE_RESULT_BYTE_EQUAL",complete_read_roster:reads,whole_sources:reads.length,source_bytes:fullCapture.source_bytes,complete_result:value,result_identity:id(raw),complete_capture_identity:id(JSON.stringify(fullCapture,null,2)+"\n"),scope:{actual_CPython:false,actual_native:false,actual_Torch:false,real_qualification:false,refs:false}};
}
