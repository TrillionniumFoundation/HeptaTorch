async function replaySqrtIntegrationSourcePeer(P,readBlobRawString,capture) {
"use strict";
if(typeof readBlobRawString!=="function"||typeof capture!=="function")throw new TypeError("complete raw SHA reader and synchronous capture are required");
const checks=[],readRows=new Array(P.complete_unique_reads.length),raws=Object.create(null),bySHA=new Map(),boot=[];
let U,T,G;
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok){const error=new Error("Sqrt integration SOURCE replay: "+label);error.complete_replay_capture={complete_checks:checks.slice(),complete_read_roster:readRows.slice()};throw error;}};
const preserve=event=>{const result=capture(event);if(result!==undefined)throw new TypeError("capture must synchronously preserve the complete value and return undefined");};
need(P.schema==="heptatorch.sqrt-integration.independent-peer-fixed-input.v1"&&P.status==="SOURCE_ONLY","fixed SOURCE input schema");
need(Array.isArray(P.complete_unique_reads)&&P.complete_unique_reads.length===113,"complete113 unique SOURCE reads");
for(let n=0;n<P.complete_unique_reads.length;n++){
 const r=P.complete_unique_reads[n];
 need(r.ordinal===n&&typeof r.label==="string"&&/^[0-9a-f]{40}$/.test(r.pin.blob_sha)&&Number.isSafeInteger(r.pin.bytes)&&r.pin.bytes>=0&&/^[0-9a-f]{64}$/.test(r.pin.sha256),"complete fixed read row "+n);
 need(!bySHA.has(r.pin.blob_sha)&&!P.fixed_aggregate_GET_prohibitions.includes(r.pin.blob_sha),"unique source object and no logical aggregate GET "+n);bySHA.set(r.pin.blob_sha,r);
}
const helperNames=["identity","utf8","git"];
for(let n=0;n<3;n++){
 const r=P.complete_unique_reads[n];need(same(r.pin,P.helpers[helperNames[n]]),"fixed helper source order "+n);
 let raw;try{raw=await readBlobRawString(r.pin.blob_sha);}catch(error){preserve({phase:"complete-source-read-failure",ordinal:n,pin:r.pin,complete_error:error,complete_read_roster:readRows.slice()});throw error;}
 if(typeof raw!=="string"){preserve({phase:"complete-source-nonstring",ordinal:n,pin:r.pin,complete_response:raw});throw new TypeError("helper reader must return complete raw string");}
 boot.push(raw);raws[r.pin.blob_sha]=raw;
}
U=new Function(boot[0])();T=new Function("return ("+boot[1]+");")()();G=new Function("return ("+boot[2]+");")()(T);
const verifyRead=(r,raw)=>{
 need(typeof raw==="string","whole source string "+r.ordinal);
 const identity=U.identity(raw),git=G.gitBlob(T.encode(raw));
 need(same(identity,{bytes:r.pin.bytes,sha256:r.pin.sha256})&&git===r.pin.blob_sha,"whole UTF8/SHA256/Git identity "+r.ordinal);
 raws[r.pin.blob_sha]=raw;readRows[r.ordinal]={ordinal:r.ordinal,label:r.label,aliases:r.aliases,blob_sha:git,...identity,whole_read:true};
};
for(let n=0;n<3;n++)verifyRead(P.complete_unique_reads[n],boot[n]);
for(let start=3;start<P.complete_unique_reads.length;start+=4){
 const group=P.complete_unique_reads.slice(start,start+4);
 const completed=await Promise.allSettled(group.map(r=>readBlobRawString(r.pin.blob_sha)));
 let firstFailure=null;
 for(let j=0;j<group.length;j++){
  const r=group[j],out=completed[j];
  if(out.status==="rejected"){const item={ordinal:r.ordinal,pin:r.pin,complete_error:out.reason};readRows[r.ordinal]={ordinal:r.ordinal,label:r.label,pin:r.pin,status:"READ_THROW",complete_error:out.reason};if(firstFailure===null)firstFailure=item;continue;}
  try{verifyRead(r,out.value);}catch(error){readRows[r.ordinal]={ordinal:r.ordinal,label:r.label,pin:r.pin,status:"WHOLE_IDENTITY_REFUSAL",complete_response:out.value,complete_error:{name:error.name,message:error.message,stack:error.stack}};if(firstFailure===null)firstFailure={ordinal:r.ordinal,pin:r.pin,complete_error:error};}
 }
 if(firstFailure!==null){preserve({phase:"complete-source-batch-failure",first_failure:firstFailure,complete_read_roster:readRows.slice(),complete_checks:checks.slice()});throw firstFailure.complete_error;}
}
need(readRows.every((r,n)=>r&&r.ordinal===n&&r.whole_read===true),"all complete original source rows preserved in planned order");
need(readRows.reduce((sum,r)=>sum+r.bytes,0)===P.source_bytes,"complete source byte census");
const get=pin=>{need(bySHA.has(pin.blob_sha)&&same(bySHA.get(pin.blob_sha).pin,{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"source pin remains in complete allowlist "+pin.blob_sha);return raws[pin.blob_sha];};
const whole={},assembled=[];
for(const [role,binding]of Object.entries(P.large_sources)){
 const manifest=JSON.parse(get(binding.manifest)),parts=manifest.parts||manifest.complete_parts;
 need(same(manifest.whole,binding.whole)&&Array.isArray(parts)&&parts.length>0,"whole manifest identity "+role);
 let byteOffset=0,charOffset=0;const pieceRaws=[],piecePins=new Set();
 for(let n=0;n<parts.length;n++){
  const part=parts[n],raw=get(part);
  need(part.ordinal===n&&!piecePins.has(part.blob_sha),"unique contiguous original part order "+role+" "+n);piecePins.add(part.blob_sha);
  need((part.byte_offset??part.start)===byteOffset&&part.bytes<=900000,"bounded original byte offset "+role+" "+n);
  if(part.character_offset!==undefined)need(part.character_offset===charOffset&&part.character_end===charOffset+raw.length,"complete original character offset "+role+" "+n);
  if(part.end!==undefined)need(part.end===byteOffset+part.bytes,"complete original byte endpoint "+role+" "+n);
  pieceRaws.push(raw);byteOffset+=part.bytes;charOffset+=raw.length;
 }
 const raw=pieceRaws.join(""),identity=U.identity(raw),git=G.gitBlob(T.encode(raw));
 need(byteOffset===binding.whole.bytes&&same(identity,{bytes:binding.whole.bytes,sha256:binding.whole.sha256})&&git===binding.whole.blob_sha,"whole reconstructed UTF8/SHA/Git body "+role);
 if(manifest.whole_characters!==undefined)need(raw.length===manifest.whole_characters,"whole original character extent "+role);
 whole[role]=raw;assembled.push({role,manifest:binding.manifest,whole:binding.whole,parts:parts.length,bytes:byteOffset,characters:charOffset,whole_aggregate_GET:false});
}
const corrections=JSON.parse(get(P.own_history.corrections)),versions=corrections.complete_versions;
need(versions.final===get(P.reviewer)&&corrections.complete_corrections.length===2,"complete final reviewer after two recorded own corrections");
for(let n=0;n<2;n++){
 const correction=corrections.complete_corrections[n],before=n===0?versions.first:versions.second,after=n===0?versions.second:versions.final;
 need(same(U.identity(before),correction.before)&&same(U.identity(after),correction.after),"reviewer correction full endpoints "+n);
 let raw=before;for(const e of correction.complete_edits){need(raw.slice(e.offset,e.offset+e.before.length)===e.before,"exact peer correction forward "+n);raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);}need(raw===after,"complete peer correction forward "+n);
 for(const e of correction.complete_edits.slice().reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"exact peer correction inverse "+n);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}need(raw===before,"complete peer correction inverse "+n);
 const failure=JSON.parse(get(P.own_history.failures[n]));
 need(failure.complete_reviewer_source===before&&failure.production_modified===false&&failure.actual_execution===false,"complete original own failure retained "+n);
}
const fn=new Function("return ("+get(P.reviewer)+");")();
let result;
try{result=fn({pins:P.subject,raw:raws,whole},U,T,G);}catch(error){preserve({phase:"independent-source-review-failure",complete_error:{name:error?.name,message:error?.message,stack:error?.stack},complete_review_capture:error?.complete_review_capture??null,complete_read_roster:readRows.slice()});throw error;}
const actualRaw=JSON.stringify(result,null,2)+"\n",actual=U.identity(actualRaw),actualGit=G.gitBlob(T.encode(actualRaw));
preserve({phase:"complete-review-result-before-comparison",complete_result_raw:actualRaw,identity:actual,blob_sha:actualGit});
need(actualRaw===whole.expected_result,"entire generated SOURCE result byte-identical to frozen complete result");
need(result.independent_source_check_count===P.expected_source_checks&&result.scope.actual_native_executed===false&&result.scope.actual_Torch_executed===false&&result.scope.actual_Python_executed===false,"complete SOURCE count and no actual qualification");
return {schema:"heptatorch.sqrt-integration.independent-peer-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_RESULT_BYTE_IDENTICAL",complete_source_result:{blob_sha:actualGit,...actual},complete_expected_result:P.large_sources.expected_result,complete_result_captured_before_comparison:true,complete_read_roster:readRows,whole_source_objects:readRows.length,whole_source_bytes:readRows.reduce((s,r)=>s+r.bytes,0),complete_large_source_assemblies:assembled,complete_replay_checks:checks,replay_check_count:checks.length,independent_source_check_count:result.independent_source_check_count,complete_reviewer_corrections:P.own_history,scope:{source_only:true,logical_aggregate_GET:0,actual_Python:0,native:0,Torch:0,payload:0,job_log:0,START:0,refs:0,old_component_suite_repeated:false},population:result.population};
}