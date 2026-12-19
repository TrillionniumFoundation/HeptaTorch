async function replay3884OriginalAdam16Ready(ready,readBlobRawString){
"use strict";
const U=new Function(ready.complete_identity_source)(), seen=new Map(),received=[],checks=[];
function need(x,m){if(!x)throw Error(m);checks.push({label:m,ok:true});}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
async function get(pin){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"fixed whole Git input locator");
 if(seen.has(pin.blob)){const old=seen.get(pin.blob);need(eq(U.identity(old),{bytes:pin.bytes,sha256:pin.sha256}),"one blob cannot acquire two identities");return old;}
 const raw=await readBlobRawString(pin.blob);need(typeof raw==="string"&&eq(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"complete remote bytes "+pin.blob);
 seen.set(pin.blob,raw);received.push({blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256});return raw;
}
async function whole(pin){
 const manifest=JSON.parse(await get(pin));need(manifest.schema==="heptatorch.complete-UTF8-parts.v1"&&manifest.part_byte_limit===900000&&manifest.parts.length>0,"fixed whole UTF8 parts schema");
 let raw="",offset=0;const names=new Set();
 for(let i=0;i<manifest.parts.length;i++){
  const row=manifest.parts[i];need(row.index===i&&row.byte_offset===offset&&row.bytes>0&&row.bytes<=900000&&!names.has(row.path),"complete ordered disjoint source part");names.add(row.path);
  raw+=await get(row);offset+=row.bytes;
 }
 need(offset===manifest.identity.bytes&&eq(U.identity(raw),manifest.identity),"complete source part reconstruction identity");return raw;
}
need(ready.schema==="heptatorch.main3884.original16.ready.v1"&&ready.source_only===true&&ready.native_executed===false,"fixed source-only ready");
need(eq(U.identity(ready.complete_identity_source),ready.identity_source),"entire identity implementation");
const I=JSON.parse(await whole(ready.input_manifest));
const generator=await get(ready.generator),reviewer=await get(ready.reviewer),N=JSON.parse(await get(ready.native_interfaces));
const expectedRaw=await whole(ready.result_manifest);
const actual=new Function("return ("+generator+");")()(I,U);
need(JSON.stringify(actual)===expectedRaw,"entire fresh assembly including every body and edit ledger equals frozen result");
const review=new Function("return ("+reviewer+");")()(I,actual,N,U);
const expectedReview=await get(ready.review_result);
need(JSON.stringify(review)===expectedReview,"entire fresh finite interface review equals frozen result");
const roster=JSON.parse(await get(ready.production_roster));
need(roster.production_files===31&&roster.files.length===31,"complete31 production delta");
need(eq(roster.files.map(x=>x.path).sort(),Object.keys(actual.complete_production_changes).sort()),"complete production file population");
let total=0;
for(const row of roster.files){
 need(row.mode==="100644"&&row.type==="blob"&&row.encoding==="utf-8"&&row.whole_remote_readback===true,"ordinary whole UTF8 production file");
 need(await get(row)===actual.complete_production_changes[row.path],"entire emitted production body "+row.path);total+=row.bytes;
}
need(total===roster.total_bytes,"whole production byte total");
const failure=JSON.parse(await get(ready.original_generator_failure));
need(typeof failure.generator==="string"&&failure.current_production_failed===false,"original source-only generator failure preserved");
const initial={...I,source_helper:failure.exact_failed_input_reconstruction.complete_source_helper};
need(eq(U.identity(JSON.stringify(initial)),failure.input_identity)&&eq(failure.input_identity,failure.exact_failed_input_reconstruction.expected),"complete original failed input reconstructs exactly");
const reviewerHistory=JSON.parse(await get(ready.reviewer_history));
need(reviewerHistory.production_changed===false&&typeof reviewerHistory.first.error==="string"&&typeof reviewerHistory.second.error==="string","two original reviewer schema mistakes retained without production changes");
for(const fix of [reviewerHistory.fix1,reviewerHistory.fix2]){
 let f=fix.complete_before;
 for(const[a,b]of fix.edits){need(f.split(a).length===2,"full reader fix forward context");f=f.replace(a,b);}
 need(f===fix.complete_after,"entire reader fix forward");
 for(const[a,b]of [...fix.edits].reverse()){need(f.split(b).length===2,"full reader fix inverse context");f=f.replace(b,a);}
 need(f===fix.complete_before,"entire reader fix inverse");
}
need(reviewerHistory.fix2.complete_after===reviewer,"final reviewer exact history");
return {
 schema:"heptatorch.main3884.original16.fresh-source-publication-replay.v1",
 status:"PASS_COMPLETE_SOURCE_PUBLICATION_REPLAY_ONLY",check_count:checks.length,checks,
 complete_received_unique_inputs:received,
 assembly_checks:actual.check_count,interface_checks:review.check_count,
 complete_assembly_identity:U.identity(JSON.stringify(actual)),
 complete_review_identity:U.identity(JSON.stringify(review)),
 production_files:roster.production_files,production_bytes:total,
 source:roster.source,Owner_source:JSON.parse(I.native_contract).Owner_source,
 expected_both_images:review.expected_both_images,
 workflow_steps:review.workflow_steps,workflow_pins:review.workflow_complete_pins,
 original_current_cases_preserved:true,original_reference_complete:true,
 original_24_c55d_step_dtype_failure_records_unchanged:true,
 actual_3884_original16_qualification:"PENDING",
 Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false
};
}