async function replayTensor188DriverDataExtractor(input,readWhole){
"use strict";
const need=(v,m)=>{if(!v)throw Error("data extractor replay: "+m);},sources={},reads=[];
need(input?.schema==="heptatorch.public.tensor3908.data-extractor-source-input.v1"&&input.SOURCE_and_NON_NATIVE_only===true&&typeof readWhole==="function","fixed SOURCE-only input");
for(const[key,p]of Object.entries(input.sources)){const raw=await readWhole(p);need(typeof raw==="string","whole source "+key);sources[key]=raw;reads.push({role:key,...p});}
const U=new Function(sources.identity)(),T=new Function(sources.utf8+";return createStrictUtf8();")(),G=new Function(sources.git_identity+";return createReceiptGitBlobIdentity;")()(T),id=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)});
function check(raw,p){const a=id(raw);need(a.blob_sha===p.blob_sha&&a.bytes===p.bytes&&a.sha256===p.sha256,"whole source identity");return raw;}
for(const[key,p]of Object.entries(input.sources))check(sources[key],p);
const control=check(await readWhole(input.controls),input.controls),expected=check(await readWhole(input.expected_projection),input.expected_projection),ledger=JSON.parse(check(await readWhole(input.complete_derivation),input.complete_derivation));
need(JSON.stringify(id(ledger.complete_before))===JSON.stringify(ledger.before)&&JSON.stringify(id(ledger.complete_after))===JSON.stringify(ledger.after)&&ledger.complete_after===sources.extractor,"complete before/after identity");
let raw=ledger.complete_before;for(const e of ledger.edits){need(raw.slice(e.offset,e.offset+e.old.length)===e.old,"complete forward interval");raw=raw.slice(0,e.offset)+e.replacement+raw.slice(e.offset+e.old.length);}need(raw===ledger.complete_after,"whole forward");
for(const e of [...ledger.edits].reverse()){need(raw.slice(e.offset,e.offset+e.replacement.length)===e.replacement,"complete inverse interval");raw=raw.slice(0,e.offset)+e.old+raw.slice(e.offset+e.replacement.length);}need(raw===ledger.complete_before,"whole inverse");
const result=new Function(control+";return checkTensor188DriverDataExtractor;")()(sources),{complete_typed_control_captures,...projection}=result;
need(JSON.stringify(projection,null,2)+"\n"===expected,"entire deterministic assertions equal");
return{schema:"heptatorch.public.tensor3908.data-extractor-source-fresh.v1",status:"PASS_SOURCE_AND_27_NON_NATIVE_ASSERTIONS_ONLY",complete_source_reads:reads,complete_result:result,complete_deterministic_projection:projection,full_new_Error_stack_captures_preserved:true,full_stack_equality_not_claimed:true,actual_driver_calls:0,actual_tools:0,actual_payload_reads:0,actual_GO_START_or_refs:0};
}
