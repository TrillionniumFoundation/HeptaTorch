async function replayTensor3908BoundedReceiverSource(input,io,U){
"use strict";
const need=(v,n)=>{if(!v)throw Error("Tensor3908 bounded source replay: "+n);};
need(input.schema==="heptatorch.public-tensor3908.bounded-source-replay-input.v1","fixed input schema");
const roles=Object.entries(input.bindings),production=input.complete_production;
need(production.length===16&&new Set(production.map(r=>r.path)).size===16,"exact unique16 production paths");
const requests=roles.map(([role,pin])=>({role,pin})).concat(production.map(p=>({role:"production:"+p.path,pin:p})));
const unique=[],seen=new Map();for(const r of requests){need(/^[0-9a-f]{40}$/.test(r.pin.blob_sha)&&Number.isSafeInteger(r.pin.bytes)&&r.pin.bytes>=0&&/^[0-9a-f]{64}$/.test(r.pin.sha256),"complete immutable pin "+r.role);const before=seen.get(r.pin.blob_sha);if(before){need(before.bytes===r.pin.bytes&&before.sha256===r.pin.sha256,"same whole identity across roles "+r.role);}else{seen.set(r.pin.blob_sha,r.pin);unique.push(r.pin);}}
const received=new Map();
const settled=await Promise.allSettled(unique.map(async pin=>{
 const raw=await io.read(pin);
 need(typeof raw==="string","whole UTF8 source returned "+pin.blob_sha);
 const fact=U.identity(raw);need(fact.bytes===pin.bytes&&fact.sha256===pin.sha256,"whole source exact identity "+pin.blob_sha);
 received.set(pin.blob_sha,raw);return fact;
}));
for(let i=0;i<settled.length;i++)if(settled[i].status!=="fulfilled")throw settled[i].reason;
const raw=role=>received.get(input.bindings[role].blob_sha),parse=role=>JSON.parse(raw(role));
const prepProgram=raw("parent_preparation_program"),prepInput=parse("parent_preparation_input");
const parent=new Function(prepProgram+";return prepareTensor3908OriginalReceiptDriver;")()(prepInput,U);
need(JSON.stringify(parent)+"\n"===raw("parent_preparation_result"),"all89 original source derivation checks reproduce complete bytes");
const correctionInput=parse("correction_input"),correction=new Function(raw("correction_program")+";return repairTensor3908ReceiverDiagnosticQuote;")()(correctionInput,U);
need(JSON.stringify(correction)+"\n"===raw("correction_result"),"all17 literal correction checks reproduce complete bytes");
need(correctionInput.driver_derivation.complete_before===parent.complete_current,"complete retained invalid draft lineage");
need(correction.complete_generator.complete_after===raw("constructor")&&correction.complete_reviewer_final.complete_after===raw("reviewer"),"exact corrected constructor and reviewer source");
const constructionInput=parse("construction_input");
need(constructionInput.sources["receive.py"]===correction.complete_driver.complete_after,"complete corrected production driver");
const result=new Function(raw("constructor")+";return buildTensor3908BoundedReceiver;")()(constructionInput,U);
need(JSON.stringify(result)+"\n"===raw("construction_result"),"all50 construction checks reproduce entire16-file result");
const delta=parse("bounded_driver_derivation");
need(JSON.stringify(delta)===JSON.stringify(correction.complete_final_driver_derivation),"all six bounded driver edits complete");
const reviewInput={result,construction_input:constructionInput,directory_derivation:parse("directory_derivation"),driver_derivation:delta,parent_preparation:parent};
const review=new Function(raw("reviewer")+";return reviewTensor3908BoundedReceiverSource;")()(reviewInput,U);
need(JSON.stringify(review)+"\n"===raw("review_result"),"all141 finite interface checks reproduce entire result");
for(const p of production){const name=p.path.startsWith(result.namespace+"/")?p.path.slice(result.namespace.length+1):p.path;need(received.get(p.blob_sha)===result.complete_files[name],"entire generated and remote production file "+p.path);}
need(parent.check_count===89&&correction.check_count===17&&result.check_count===50&&review.check_count===141,"exact source-only counts");
return{schema:"heptatorch.public-tensor3908.bounded-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
 complete_read_roster:unique.map(p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})),
 complete_production:production.map(p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})),
 complete_result_identities:{parent_preparation:U.identity(raw("parent_preparation_result")),literal_correction:U.identity(raw("correction_result")),construction:U.identity(raw("construction_result")),finite_review:U.identity(raw("review_result"))},
 source_check_counts:{parent_preparation:89,literal_correction:17,construction:50,finite_interface:141,total:297},
 complete_whole_results_equal:true,all16_production_sources_equal:true,
 original_memory_draft_and_missed_literal_quote_preserved:true,
 bounded_profile:result.complete_contract.memory_limits,
 planned_CPython_controls:{positive:5,negative:7,executed:false},
 actual_selected_population:null,actual_selected_bytes:null,actual_encoded_bytes:null,
 Python_executed:false,original_archive_received:false,archived_code_executed:false,native_reexecuted:false,public_tensor_qualified:false};
}
