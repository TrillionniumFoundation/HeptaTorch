async function replay3908DptrActivationCascade(ready,readBlobRaw,actualReceiptPublication,onEvent){
"use strict";
const U=new Function(ready.complete_identity_source)(),id=x=>U.identity(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const checks=[],seen=new Map(),cache=new Map(),need=(v,m)=>{if(!v)throw Error("dptr activation replay: "+m);checks.push(m);};
async function get(pin,role){
 const blob=pin.blob||pin.blob_sha;need(/^[0-9a-f]{40}$/.test(blob)&&Number.isSafeInteger(pin.bytes)&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole immutable input pin "+role);
 let raw=cache.get(blob);if(raw===undefined)raw=await readBlobRaw(blob);need(typeof raw==="string","complete original raw input "+role);cache.set(blob,raw);
 need(same(id(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole original bytes/SHA "+role);
 const row=Object.freeze({blob,bytes:pin.bytes,sha256:pin.sha256});need(!seen.has(blob)||same(seen.get(blob),row),"consistent whole input identity "+role);seen.set(blob,row);
 if(onEvent)await onEvent({phase:"complete_input",role,identity:row,unique_inputs:seen.size});return raw;
}
const manifestRaw=await get(ready.input,"fixed activation input manifest"),m=JSON.parse(manifestRaw);
need(m.schema==="heptatorch.main3908.dptr-inline.activation-prepared-inputs.v1"&&m.disabled_publication==="7e6894c87b2e94e424825e5ce46345cd2222ba45","fixed published disabled input family");
const rosterRaw=await get(m.original_production_roster,"whole original80 production roster"),rows=JSON.parse(rosterRaw),before={};
need(rows.length===80&&new Set(rows.map(r=>r.path)).size===80,"complete unique80 production roster");
for(let i=0;i<rows.length;i+=8){
 const results=await Promise.allSettled(rows.slice(i,i+8).map(async r=>({path:r.path,raw:await get(r,"before/"+r.path)})));
 for(const r of results){if(r.status!=="fulfilled")throw r.reason;before[r.value.path]=r.value.raw;}
}
for(const [name,pin]of Object.entries(m.original_five_generators))await get(pin,"preserved original generator "+name);
const qRaw=await get(m.actual_qualification_template,"complete actual qualification template"),bindingsRaw=await get(m.actual_qualification_bindings,"whole actual evidence binding map"),bindings=JSON.parse(bindingsRaw);
need(bindings.publication===null&&bindings.pending===true&&bindings.source_publication==="4dc5adb46558401ec5e4897fb404423ec44a1e4e"
 &&bindings.qualification.blob_sha===m.actual_qualification_template.blob
 &&same({bytes:bindings.qualification.bytes,sha256:bindings.qualification.sha256},id(qRaw)),"exact publication-pending source receipt inputs");
const sourceConsumer=rows.find(r=>r.path==="tools/current_runtime/main3908_dptr_inline_native_v1/source_receipt.py");
need(sourceConsumer.blob===bindings.original_source_consumer.blob_sha&&same({bytes:sourceConsumer.bytes,sha256:sourceConsumer.sha256},{bytes:bindings.original_source_consumer.bytes,sha256:bindings.original_source_consumer.sha256}),"actual qualification targets the entire unchanged original consumer");
const generatorRaw=await get(ready.generator,"complete activation generator"),reviewerRaw=await get(ready.reviewer,"complete independent cross-file reviewer");
const generate=new Function("return ("+generatorRaw+");")(),review=new Function("return ("+reviewerRaw+");")();
const I={schema:"heptatorch.main3908.dptr-inline.complete-activation-input.v1",disabled_publication:m.disabled_publication,
 complete_production_roster:rosterRaw,complete_before_files:before,
 complete_actual_qualification_template:qRaw,actual_qualification_template_identity:id(qRaw),
 evidence_repository_inputs:bindings.required_repository_inputs,actual_receipt_publication:actualReceiptPublication};
if(actualReceiptPublication===null||actualReceiptPublication===undefined){
 const failures=[];for(const [label,value]of [["missing",null],["empty",""],["malformed","not-a-commit"],["zero","0".repeat(40)],["disabled-source",m.disabled_publication],["original-source-head",bindings.source_publication]]){
  let caught=null;try{generate({...I,actual_receipt_publication:value},U);}catch(e){caught=String(e);}
  need(caught==="Error: dptr activation: actual independent receipt publication supplied by Root","exact missing/wrong publication refusal "+label);
  failures.push({label,publication:value,complete_refusal:caught,enabled_source_created:false});
 }
 return {schema:"heptatorch.main3908.dptr-inline.activation-preparation-replay.v1",status:"HOLD_REAL_ROOT_RECEIPT_PUBLICATION_REQUIRED",
  complete_input_manifest:id(manifestRaw),complete_before80:rows,complete_actual_template:id(qRaw),complete_actual_bindings:id(bindingsRaw),
  complete_generator:id(generatorRaw),complete_reviewer:id(reviewerRaw),
  complete_publication_refusal_controls:failures,complete_read_roster:[...seen.values()].sort((a,b)=>a.blob<b.blob?-1:a.blob>b.blob?1:0),
  checks:[...checks].sort(),check_count:checks.length,positive_activation_executed:false,enabled_production_created:false,actual_Python_executed:false,
  actual_native_executed:false,actual_Torch_executed:false,refs_modified:false};
}
if(ready.actual_receipt_publication!==null&&ready.actual_receipt_publication!==undefined)need(actualReceiptPublication===ready.actual_receipt_publication,"exact final Root receipt publication parameter");
const activation=generate(I,U);if(onEvent)await onEvent({phase:"activation_source_generated",check_count:activation.check_count,changed_files:Object.keys(activation.complete_changed_files).length});
const reviewed=review(I,activation,U);need(reviewed.status==="PASS_COMPLETE_SOURCE_ACTIVATION_CASCADE_ONLY"&&reviewed.actual_native_executed===false,"complete source-only independent reviewer");
if(ready.expected_activation)need(same(id(JSON.stringify(activation,null,2)+"\n"),ready.expected_activation),"entire activation result exactly replays");
if(ready.expected_review)need(same(id(JSON.stringify(reviewed,null,2)+"\n"),ready.expected_review),"entire finite reviewer result exactly replays");
return {schema:"heptatorch.main3908.dptr-inline.activation-complete-replay.v1",status:"PASS_COMPLETE_SOURCE_ACTIVATION_REPLAY_ONLY",
 complete_input_manifest:id(manifestRaw),actual_receipt_publication:actualReceiptPublication,
 complete_activation:activation,complete_review:reviewed,
 complete_read_roster:[...seen.values()].sort((a,b)=>a.blob<b.blob?-1:a.blob>b.blob?1:0),checks:[...checks].sort(),check_count:checks.length,
 Python_executed:false,native_executed:false,Torch_executed:false,archive_executed:false,refs_modified:false,
 native_qualification:"HOLD_ACTUAL_NATIVE_ELF_STACK_AND_BEHAVIOR_REQUIRED"};
}
