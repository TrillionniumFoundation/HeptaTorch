async function replayW9MetadataReuseIndependentPeer(packet,readBlobRawString){
"use strict";
const reads=[],cache=new Map();let checks=0;
function need(v,m){checks++;if(!v)throw Error("W9 independent peer replay: "+m);}
function equal(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const A=Object.keys(a).sort(),B=Object.keys(b).sort();return A.length===B.length&&A.every((k,i)=>k===B[i]&&equal(a[k],b[k]));}
need(packet.schema==="heptatorch.fixed1071.metadata-reuse.independent-replay-input.v1"&&packet.original_payload_or_log_reads_allowed===false&&packet.actual_receiver_or_START_allowed===false,"fixed SOURCE and saved-metadata-only replay scope");
const identityRaw=await readBlobRawString(packet.identity.blob_sha),U=new Function(identityRaw)(),utf8Raw=await readBlobRawString(packet.utf8.blob_sha),UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()(),gitRaw=await readBlobRawString(packet.git_identity.blob_sha),G=new Function("return ("+gitRaw+");")()(UTF8),git=raw=>G.gitBlob(UTF8.encode(raw));
const pin=raw=>({blob_sha:git(raw),...U.identity(raw)}),same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
for(const[role,p,raw]of[["identity",packet.identity,identityRaw],["utf8",packet.utf8,utf8Raw],["git_identity",packet.git_identity,gitRaw]]){need(same(pin(raw),p),"complete bootstrap "+role);cache.set(p.blob_sha,{pin:p,raw});reads.push({role,...p});}
async function read(p,role){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=2097152&&/^[0-9a-f]{64}$/.test(p.sha256),"bounded fixed source or metadata pin "+role);if(cache.has(p.blob_sha)){const v=cache.get(p.blob_sha);need(same(v.pin,p),"exact source/metadata reuse "+role);return v.raw;}const raw=await readBlobRawString(p.blob_sha);need(typeof raw==="string"&&same(pin(raw),p),"whole Git/bytes/SHA "+role);cache.set(p.blob_sha,{pin:p,raw});reads.push({role,...p});return raw;}
const parse=new Function(await read(packet.lossless,"lossless"))();
const inputRaw=await read(packet.fixed_input,"fixed-input"),I=parse(inputRaw).value,reviewRaw=await read(packet.reviewer,"peer-reviewer");
for(const row of I.complete_inputs)I[row.role]={pin:row.pin,raw:await read(row.pin,"SOURCE/"+row.role)};
const sourceResult=new Function(reviewRaw+"\nreturn reviewFixed1071ReuseSourceAndEvidence;")()(I,U,git,parse),sourceRaw=JSON.stringify(sourceResult,null,2)+"\n";
need(sourceRaw===await read(packet.expected_source_result,"expected-full-source-review"),"entire527-check SOURCE review output byte equality");
const runControls=new Function(I.controls.raw+"\nreturn runNonNativeFixed1071ReuseControls;")();
const controls=await runControls({schema:"heptatorch.fixed1071.metadata-reuse.independent-NON_NATIVE-controls-input.v1",reviewer:I.strict,fixture_builder:I.fixture_builder},U,git,parse);
const expectedControls=parse(I.controls_result.raw).value;
need(JSON.stringify(controls.complete_semantic_result,null,2)+"\n"===I.controls_semantic.raw,"all14 deterministic NON_NATIVE semantic observations byte equality");
need(controls.complete_executions.length===14,"all14 full counterfactuals repeated locally");
const fullExceptions=[];
for(let i=0;i<14;i++){
 const a=controls.complete_executions[i],b=expectedControls.complete_executions[i];
 need(equal(a.summary,b.summary)&&equal(a.complete_synthetic_fixture,b.complete_synthetic_fixture)&&equal(a.complete_metadata_read_ledger,b.complete_metadata_read_ledger)&&equal(a.complete_reviewer_return,b.complete_reviewer_return),"complete deterministic counterfactual data/return "+i);
 if(a.complete_exception){need(a.complete_exception.name===b.complete_exception.name&&a.complete_exception.message===b.complete_exception.message&&a.complete_exception.original_thrown_value_type===b.complete_exception.original_thrown_value_type&&typeof a.complete_exception.complete_stack==="string","counterfactual exception identity with full new stack retained "+i);fullExceptions.push({variant:a.summary.variant,complete_exception:a.complete_exception});}else need(b.complete_exception===null,"positive case has no invented exception");
}
const actualPacket=parse(I.actual_input.raw).value,whitelist=new Map(I.complete_original_metadata_read_whitelist.map(p=>[p.blob_sha,p])),actualReads=[];
need(whitelist.size===63&&I.complete_original_metadata_read_whitelist.length===63,"exact saved63 metadata read capability");
const actualResult=await new Function(I.strict.raw)()(actualPacket,{identity:U.identity,gitBlob:git,parseLossless:parse,readRaw:async sha=>{const p=whitelist.get(sha);need(!!p,"actual metadata reviewer cannot follow any payload/log or unknown locator");actualReads.push(p);return read(p,"saved-W9-metadata/"+sha);}});
const actualRaw=JSON.stringify(actualResult,null,2)+"\n";
need(actualRaw===I.root_result.raw,"entire original106384-byte actual metadata result remains byte-identical");
need(actualReads.length===63&&equal(actualResult.complete_metadata_reads,I.complete_original_metadata_read_whitelist),"all63 exact original metadata bodies and order");
const proof={
schema:"heptatorch.fixed1071.metadata-reuse.independent-replay-proof.v1",
status:"PASS_INDEPENDENT_SOURCE_COUNTERFACTUALS_AND_UNCHANGED_SAVED_W9_METADATA",
complete_source_review:packet.expected_source_result,
complete_actual_metadata_result:I.root_result.pin,
complete_strict_source:I.strict.pin,
SOURCE_checks:sourceResult.checks,
NON_NATIVE_controls:controls.complete_semantic_result.controls,
NON_NATIVE_controls_passed:controls.complete_semantic_result.passed_controls,
NON_NATIVE_semantic_identity:U.identity(I.controls_semantic.raw),
all_complete_synthetic_fixtures_returns_and_read_ledgers_replayed_exactly:true,
counterfactual_exception_stacks_retained_separately:true,
counterfactual_exception_stacks_are_not_byte_equality_targets:true,
original_actual_metadata_checks:actualResult.checks,
original_actual_metadata_reads:actualReads.length,
original_actual_metadata_bytes:actualReads.reduce((n,p)=>n+p.bytes,0),
original_actual_metadata_output_byte_equal:true,
complete_read_roster:reads,
unique_whole_reads:reads.length,
unique_whole_bytes:reads.reduce((n,p)=>n+p.bytes,0),
replay_checks:checks,
actual_original_payload_or_log_reads:0,
actual_receiver_or_codec_calls:0,
actual_STARTs:0,
native_or_Torch_or_numerical_qualifications:false,
refs_written:false
};
cache.clear();
return{proof,complete_NON_NATIVE_reexecution_exceptions:fullExceptions};
}
