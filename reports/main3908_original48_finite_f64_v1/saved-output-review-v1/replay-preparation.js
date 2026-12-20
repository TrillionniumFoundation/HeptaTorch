async function replayFiniteF64SavedOutputPreparation(map,readSource,U,git,onEvent){
"use strict";
const checks=[],rows=[],cache=new Map();
function need(v,label,slot){if(!v)throw Error("F64 saved-output preparation: "+label);if(slot===undefined)checks.push({label,pass:true});else checks[slot]={label,pass:true};}
function event(value){if(onEvent){const r=onEvent(value);need(r===undefined,"synchronous complete SOURCE capture");}}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
need(map.schema==="heptatorch.main3908.finite-F64.saved-output-review-source-map.v1"&&map.GO_publication==="d245a6871f75084edbcf2cec70f0b28896c14367","exact published source map");
need(map.actual_outputs===null&&map.scope.actual_output_reads===0&&map.scope.original_payload_reads===0&&map.scope.actual_loader_or_START_called===false,"no actual output or payload admission");
need(typeof readSource==="function"&&typeof U.identity==="function"&&typeof git==="function","complete source-read and identity interfaces");
async function read(p,label){
 if(cache.has(p.blob_sha))return cache.get(p.blob_sha);
 const ordinal=rows.length;rows.push({ordinal,label,pin:p,complete_verified:false});const slot=checks.length;checks.push({label:label+" full text/SHA/Git",pass:false});
 const promise=(async()=>{const raw=await readSource(p.blob_sha,label);need(typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&git(raw)===p.blob_sha,label+" full text/SHA/Git",slot);rows[ordinal]={ordinal,label,pin:p,complete_verified:true};return raw;})();cache.set(p.blob_sha,promise);return promise;
}
const sourceRows=map.complete_sources,completeSources=Object.fromEntries(sourceRows.map(p=>[p.blob_sha,null]));
for(let i=0;i<sourceRows.length;i+=4){const group=sourceRows.slice(i,i+4),results=await Promise.allSettled(group.map((p,j)=>read(p,"source/"+(i+j))));for(let j=0;j<results.length;j++){if(results[j].status!=="fulfilled")throw results[j].reason;completeSources[group[j].blob_sha]=results[j].value;}}
const extra=await Promise.allSettled([read(map.GO,"complete-GO"),read(map.review_program,"complete-reviewer"),read(map.expected_pending,"complete-expected-pending")]);for(const r of extra)if(r.status!=="fulfilled")throw r.reason;
const input={schema:"heptatorch.main3908.finite-F64.saved-output-review-source-input.v1",GO_publication:map.GO_publication,GO_pin:map.GO,complete_GO:extra[0].value,complete_sources:completeSources};
const pPin=sourceRows.find(p=>p.blob_sha==="8a21e300b3518aa59dd72e3541e291a7082fc53c");need(!!pPin,"same lossless JSON type factory source");
const P=new Function("return ("+completeSources[pPin.blob_sha]+");")()(U),factory=new Function("return ("+extra[1].value+");")(),review=factory(U,P,git,input),pending=review.pending(),raw=JSON.stringify(pending,null,2)+"\n";
event({phase:"complete-SOURCE-pending-before-comparison",complete_raw:raw,identity:{blob_sha:git(raw),...U.identity(raw)}});
need(raw===extra[2].value,"complete source-pending output exact");
need(pending.status==="SOURCE_READY_WAITING_COMPLETE_FROZEN_ACTUAL_OUTPUTS"&&pending.actual_output_reads===0&&pending.original_payload_reads===0&&pending.actual_loader_or_START_called===false,"real pending outcome remains unexecuted");
need(rows.every(r=>r.complete_verified)&&checks.every(r=>r.pass),"all reserved original source rows and checks completed");
return{schema:"heptatorch.main3908.finite-F64.saved-output-review-preparation-replay.v1",status:"PASS_SOURCE_ONLY_PREPARATION",complete_source_read_roster:rows,complete_checks:checks,complete_pending_identity:{blob_sha:git(raw),...U.identity(raw)},complete_pending_checks:pending.complete_SOURCE_checks.length,complete_original_finite_plan_files:227,case_order:pending.case_order,expected_population:pending.expected_population,reviewer_scope:{initial_F64_SOURCE_author:true,current_actual32_executor:false,independent_of_SOURCE_authorship:false},actual_output_reads:0,original_payload_reads:0,original_log_reads:0,actual_loader_or_START_called:false,global_qualification:"HOLD",actual_native_source_and_image_bound:false};
}