async function replayFixed1071MetadataReuseSource(input,readBlobRaw,capture){
"use strict";
const checks=[],readRows=[],rawBySha=new Map();
function need(v,s){if(!v)throw Error("fixed1071 reuse SOURCE replay: "+s);checks.push(s);}
function captureNow(stage,value){if(typeof capture==="function")capture({stage,complete_value:value});}
need(input.schema==="heptatorch.Source.fixed1071.metadata-reuse-replay-input.v1"&&typeof readBlobRaw==="function","fixed input and whole pin reader");
need(input.actual_execution===false&&input.original_payloads===null&&input.actual_GO===null&&input.actual_START===null,"SOURCE-only input");
need(Array.isArray(input.complete_read_order)&&new Set(input.complete_read_order.map(r=>r.pin.blob_sha)).size===input.complete_read_order.length,"fixed unique read slots");
for(let at=0;at<input.complete_read_order.length;at+=4){
 const batch=input.complete_read_order.slice(at,at+4),settled=await Promise.allSettled(batch.map(r=>readBlobRaw(r.pin,r.role)));
 for(let j=0;j<batch.length;j++){
  const r=batch[j],s=settled[j];if(s.status!=="fulfilled"){captureNow("complete-source-read-failure",{ordinal:at+j,role:r.role,pin:r.pin,complete_settled_result:s});throw s.reason;}
  need(typeof s.value==="string","whole source body slot "+(at+j));rawBySha.set(r.pin.blob_sha,s.value);readRows.push({ordinal:at+j,role:r.role,pin:r.pin});
 }
}
const raw=p=>{need(rawBySha.has(p.blob_sha),"fixed already read source "+p.blob_sha);return rawBySha.get(p.blob_sha);};
const U=new Function(rawBySha.get(input.utilities.identity.blob_sha))(),T=new Function(rawBySha.get(input.utilities.utf8.blob_sha)+";return createStrictUtf8();")(),G=new Function(rawBySha.get(input.utilities.git.blob_sha)+";return createReceiptGitBlobIdentity;")()(T),J=new Function(rawBySha.get(input.utilities.json.blob_sha))();
const same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256,id=s=>({blob_sha:G.gitBlob(T.encode(s)),...U.identity(s)});
for(const r of readRows)need(same(id(rawBySha.get(r.pin.blob_sha)),r.pin),"whole bytes SHA Git slot "+r.ordinal);
const manifest=JSON.parse(raw(input.derivation.manifest));
need(same(manifest.complete_identity,input.derivation.complete_identity)&&manifest.aggregate_created===false&&manifest.whole_aggregate_GET_performed===false,"explicit parts-only derivation");
need(JSON.stringify(manifest.complete_parts)===JSON.stringify(input.derivation.complete_parts),"entire ordered storage roster");
let derivation="",offset=0,chars=0;
for(let i=0;i<manifest.complete_parts.length;i++){const r=manifest.complete_parts[i],part=raw(r);need(r.index===i&&r.start===offset&&r.end===r.start+r.bytes&&r.character_offset===chars&&r.character_end===chars+part.length&&r.bytes<=800000,"all contiguous derivation part extents "+i);derivation+=part;offset=r.end;chars=r.character_end;}
need(same(id(derivation),input.derivation.complete_identity),"entire reconstructed derivation bytes SHA Git");
const source={};for(const r of input.production)source[r.path.split("/").pop()]=raw(r.after);
const reviewInput={schema:"heptatorch.Source.fixed1071.metadata-reuse-complete-review-input.v1",complete_production:input.production.map(r=>({...r,complete_raw:raw(r.after)})),complete_original_sources:input.original_sources.map(r=>({...r,complete_raw:raw(r.pin)})),complete_derivation_raw:derivation,complete_derivation_pin:input.derivation.complete_identity};
const reviewed=new Function(raw(input.programs.review)+";return reviewFixed1071MetadataReuseSource;")()(reviewInput,U,T,G,J);
const reviewedRaw=JSON.stringify(reviewed,null,2)+"\n";captureNow("complete-review-before-comparison",{complete_raw:reviewedRaw});need(reviewedRaw===raw(input.expected.review),"entire SOURCE review byte equality");
const prepReads=[],prepare=new Function(source["prepare.js"]+";return prepareFixed1071DurableMetadataReuseSource;")();
const prepared=await prepare(JSON.parse(source["input.json"]),async(p,role)=>{const value=rawBySha.get(p.blob_sha);need(typeof value==="string"&&same(id(value),p),"exact preloaded SOURCE prepare "+role);prepReads.push({role,pin:p});return value;});
const preparedResult={schema:"heptatorch.Source.fixed1071.metadata-reuse-pending-prepare-result.v1",status:"PASS_SOURCE_ONLY_ACTUAL_HOLD",complete_source_receipt:prepared.source_receipt,complete_requirements:prepared.requirements(),complete_source_reads:prepReads,actual_import_or_Join_called:false};
const preparedRaw=JSON.stringify(preparedResult,null,2)+"\n";captureNow("complete-pending-prepare-before-comparison",{complete_raw:preparedRaw});need(preparedRaw===raw(input.expected.prepare),"entire pending prepare byte equality");
const controlInput=JSON.parse(raw(input.control_input));need(controlInput.complete_invoker_source===source["invoke.js"]&&controlInput.complete_cache_source===source["cache.js"]&&controlInput.complete_cache_input_raw===source["cache-input.json"],"controls bind the final exact source");
const main=await new Function(raw(input.programs.controls)+";return exerciseFixed1071MetadataReuseNonNative;")()(controlInput,value=>captureNow("main-NON_NATIVE-full-execution",value));
const mainRaw=JSON.stringify(main.stable,null,2)+"\n";captureNow("complete-main-controls-before-comparison",{complete_raw:mainRaw});need(mainRaw===raw(input.expected.controls),"entire main stable NON_NATIVE controls byte equality");
const prior=await new Function(raw(input.programs.prior_controls)+";return exerciseFixed1071PriorJournalSourceBoundary;")()(controlInput,value=>captureNow("prior-NON_NATIVE-full-execution",value));
const priorRaw=JSON.stringify(prior.stable,null,2)+"\n";captureNow("complete-prior-controls-before-comparison",{complete_raw:priorRaw});need(priorRaw===raw(input.expected.prior_controls),"entire prior stable NON_NATIVE controls byte equality");
const out={schema:"heptatorch.Source.fixed1071.metadata-reuse-complete-fresh-replay.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY",complete_read_roster:readRows,whole_source_bytes:readRows.reduce((s,r)=>s+r.pin.bytes,0),checks:checks.length,complete_checks:checks,complete_review:reviewed,complete_pending_prepare:preparedResult,complete_main_controls:main.stable,complete_prior_journal_controls:prior.stable,full_synthetic_execution_captures_emitted_before_comparison:true,synthetic_stack_bytes_claimed_equal_across_executions:false,actual_85_batch_imports:0,actual_Plan_Join_Window_calls:0,actual_original_metadata_payload_or_log_reads:0,actual_GO_START_or_refs:0,whole_project_status:"HOLD"};
captureNow("complete-fresh-output-before-return",{complete_raw:JSON.stringify(out,null,2)+"\n"});return out;
}
