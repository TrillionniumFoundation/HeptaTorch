async function replayFixed1071CaptureV2SOURCE(fixed,readWhole){
"use strict";
if(fixed.schema!=="heptatorch.fixed1071.capture-v2-fresh-input.v1"||typeof readWhole!=="function")throw Error("Exact capture-v2 fresh SOURCE input");
const cache=new Map(),reads=[];
async function get(pin,role){if(!pin||!/^[0-9a-f]{40}$/.test(pin.blob_sha)||!Number.isSafeInteger(pin.bytes)||pin.bytes<0||pin.bytes>900000||!/^[0-9a-f]{64}$/.test(pin.sha256))throw Error("Bounded SOURCE pin "+role);if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);const raw=await readWhole(pin,role);if(typeof raw!=="string")throw Error("Entire SOURCE required "+role);cache.set(pin.blob_sha,raw);reads.push({role,pin});return raw;}
const ur=await get(fixed.utilities.identity,"utility/identity"),tr=await get(fixed.utilities.utf8,"utility/utf8"),gr=await get(fixed.utilities.git,"utility/git"),jr=await get(fixed.utilities.json,"utility/json");
const U=new Function(ur)(),T=new Function(tr+";return createStrictUtf8();")(),G=new Function(gr+";return createReceiptGitBlobIdentity;")()(T),J=new Function(jr)();
const identity=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
function need(v,m){if(!v)throw Error("Capture-v2 fresh SOURCE: "+m);}
async function checked(pin,role){const raw=await get(pin,role);need(same(identity(raw),pin),"whole identity "+role);return raw;}
for(const[name,pin]of Object.entries(fixed.utilities))await checked(pin,"utility/"+name);
const program=await checked(fixed.complete_program,"complete-review-program"),inputRaw=await checked(fixed.complete_input,"complete-review-input"),expectedRaw=await checked(fixed.complete_assertions,"complete-expected-assertions"),manifestRaw=await checked(fixed.complete_first_result_manifest,"complete-first-result-manifest");
const input=J(inputRaw).value,expected=J(expectedRaw).value,m=J(manifestRaw).value;
need(m.schema==="heptatorch.fixed1071.complete-SOURCE-output-storage.v1"&&m.role==="complete-first-real-Error-control-result"&&m.whole_blob_created===false&&m.all_parts_complete_remote_readback===true&&m.maximum_part_bytes===675000,"exact first complete-output storage");
let char=0,byte=0;const chunks=[];
for(let i=0;i<m.complete_parts.length;i++){const p=m.complete_parts[i];need(p.ordinal===i&&p.character_offset===char&&p.byte_offset===byte&&p.bytes<=675000,"complete first result range "+i);const raw=await checked(p,"complete-first-result-part/"+i);need(p.character_end_exclusive===char+raw.length,"complete first result character EOF "+i);chunks.push(raw);char+=raw.length;byte+=p.bytes;}
const originalRaw=chunks.join("");need(char===m.complete_character_count&&byte===m.complete_logical_output.bytes&&same(identity(originalRaw),m.complete_logical_output),"entire first result");
const original=J(originalRaw).value;
function projection(out){return{schema:"heptatorch.fixed1071.capture-v2-complete-deterministic-assertions.v1",status:out.status,checks:out.checks,complete_checks:out.complete_checks,complete_source_reads:out.complete_source_reads,complete_case_semantics:out.complete_case_semantics,NON_NATIVE_cases:out.NON_NATIVE_cases,NON_NATIVE_operation_calls:out.NON_NATIVE_operation_calls,NON_NATIVE_tool_calls:out.NON_NATIVE_tool_calls,original_g22_35_status:out.original_g22_35_status,original_primary_outcome_reconstructed:false,actual_Plan_Join_calls:0,actual_metadata_or_payload_reads:0,actual_mutations:0,live_stacks_excluded_from_only_this_comparison_projection:true};}
const comparator={...expected};delete comparator.live_stacks_fully_preserved_in_complete_result;
need(same(expected.live_stacks_fully_preserved_in_complete_result,m.complete_logical_output)&&JSON.stringify(projection(original))===JSON.stringify(comparator),"all first assertions and first complete live stack identity");
const review=new Function(program+";return reviewFixed1071CaptureV2SOURCE;")();
const fresh=await review(input,checked),freshRaw=JSON.stringify(fresh,null,2)+"\n",freshPin=identity(freshRaw);
need(JSON.stringify(projection(fresh))===JSON.stringify(comparator),"all complete deterministic SOURCE and NON_NATIVE assertions exact");
need(fresh.original_Plan_or_Join_calls===0&&fresh.actual_index_or_payload_reads===0&&fresh.original_log_API_calls===0&&fresh.archive_or_stream_decodes===0&&fresh.actual_GO_or_START_created===0&&fresh.actual_Git_mutations===0&&fresh.refs_written===false,"all actual boundaries remain zero");
for(const row of reads)need(same(identity(cache.get(row.pin.blob_sha)),row.pin),"all whole fresh input identities");
return{schema:"heptatorch.fixed1071.capture-v2-independent-fresh-return.v1",status:"PASS_COMPLETE_ASSERTION_REPLAY_WITH_ALL_LIVE_CAPTURES_RETAINED",checks:fresh.checks,NON_NATIVE_cases:fresh.NON_NATIVE_cases,NON_NATIVE_tool_calls:fresh.NON_NATIVE_tool_calls,complete_fixed_assertions:fixed.complete_assertions,all_complete_deterministic_assertions_byte_equal:true,complete_first_result_manifest:fixed.complete_first_result_manifest,complete_first_result:m.complete_logical_output,complete_fresh_result:freshPin,complete_fresh_result_raw:freshRaw,full_result_byte_equal:freshRaw===originalRaw,live_Error_stacks_preserved_without_normalization:true,complete_fresh_source_reads:reads,unique_complete_source_reads:reads.length,original_g22_35_status:"UNKNOWN",original_primary_outcome_reconstructed:false,original_Plan_Join_calls:0,actual_index_payload_log_reads:0,archive_member_or_stream_decodes:0,actual_GO_START_or_ref_writes:0,actual_source_authorization:false};
}
