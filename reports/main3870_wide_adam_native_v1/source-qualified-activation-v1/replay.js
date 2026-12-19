async function replayWide3870SourceQualifiedActivation(ready, readBlobRawString) {
"use strict";
const U=new Function(ready.complete_identity_source)(),cache=new Map(),reads=[];
function need(v,m){if(!v)throw Error("wide3870 activation replay: "+m);}
async function get(row){
 const sha=row.blob;need(typeof sha==="string"&&/^[0-9a-f]{40}$/.test(sha),"fixed complete blob locator");
 let raw=cache.get(sha);
 if(raw===undefined){raw=await readBlobRawString(sha);need(typeof raw==="string","whole UTF8 raw string");cache.set(sha,raw);reads.push({blob:sha,...U.identity(raw)});}
 const got=U.identity(raw);need(got.bytes===row.bytes&&got.sha256===row.sha256,"whole immutable blob identity "+(row.path||sha));
 return raw;
}
const input=JSON.parse(await get(ready.inputs)),code=await get(ready.generator);
const qualification=input.actual_source_qualification;
need(qualification&&qualification.publication_commit==="37d620c173dff179bd467d4aa9590534f589e384","exact actual producing receipt");
for(const group of ["official","reports","reviews"])for(const row of Object.values(qualification[group])){
 const expected=input.fixed_actual_records[row.origin.path];
 need(expected&&expected.blob===row.origin.blob&&expected.bytes===row.identity.bytes&&expected.sha256===row.identity.sha256,"exact complete actual source input origin");
 row.raw=await get({path:row.origin.path,blob:row.origin.blob,...row.identity});
}
const activate=new Function("return ("+code+");")(),generated=activate(input,U),generatedRaw=JSON.stringify(generated,null,2)+"\n";
need(generatedRaw===await get(ready.complete_result),"entire866-check activation output matches");
for(const row of ready.production_files)need(generated.files[row.path]===await get(row),"all exact active production bytes "+row.path);
const reviewerCode=await get(ready.reviewer),review=new Function("return ("+reviewerCode+");")()(input,generated,activate,U),reviewRaw=JSON.stringify(review,null,2)+"\n";
need(reviewRaw===await get(ready.complete_review),"entire finite interface/refusal report matches");
const history=JSON.parse(await get(ready.reader_history));
for(const change of [history.first,history.second]){
 let raw=change.complete_original;
 for(const row of change.edits){
  need(raw.split(row.before).length===2&&raw.indexOf(row.before)===row.at,"exact historical reader source edit");
  need(JSON.stringify(U.identity(raw))===JSON.stringify(row.before_source),"complete reader before identity");
  raw=raw.replace(row.before,row.after);
  need(JSON.stringify(U.identity(raw))===JSON.stringify(row.after_source),"complete reader after identity");
 }
 need(raw===change.complete_current,"complete reader correction output");
 let global=raw,coordinate=raw;
 for(const row of change.edits.slice().reverse()){
  need(global.split(row.after).length===2&&coordinate.slice(row.at,row.at+row.after.length)===row.after,"both historical inverse contexts");
  global=global.replace(row.after,row.before);
  coordinate=coordinate.slice(0,row.at)+row.before+coordinate.slice(row.at+row.after.length);
 }
 need(global===change.complete_original&&coordinate===change.complete_original,"both whole historical reader corrections invert");
 need(change.original_failure.production_output_emitted===false&&change.original_failure.actual_data_modified===false,"original failed reader attempts preserve scope");
}
need(history.first.complete_current===history.second.complete_original&&history.second.complete_current===code,"complete failed draft and correction lineage");
return {schema:"heptatorch.wide3870.activation-complete-fresh-replay.v1",status:"PASS_EXACT_COMPLETE_SOURCE_QUALIFIED_ACTIVATION_REPLAY_ONLY",
complete_blob_reads:reads,unique_blobs:reads.length,complete_blob_bytes:reads.reduce((n,r)=>n+r.bytes,0),
actual_original_reports:Object.keys(qualification.reports).length,actual_evidence_files:Object.keys(input.fixed_actual_records).length,
activation_checks:generated.checks,interface_checks:review.checks,precise_missing_or_identity_refusals:review.complete_refusals.length,
complete_activation_result:U.identity(generatedRaw),complete_interface_result:U.identity(reviewRaw),complete_production:review.production_roster,
all_complete_expected_outputs_equal:true,both_complete_source_inverses:true,original_failure_history_preserved:true,
actual_new_native_image:null,actual_new_native_ELF:null,actual_new_native_stack:null,
native_or_application_executed:false,workflow_dispatched:false,ref_written:false};
}
