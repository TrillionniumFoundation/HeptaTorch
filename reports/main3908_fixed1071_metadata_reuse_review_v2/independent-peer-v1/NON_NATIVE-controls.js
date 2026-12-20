async function runNonNativeFixed1071ReuseControls(input,U,git,parseLossless){
"use strict";
const id=raw=>({blob_sha:git(raw),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
if(input.schema!=="heptatorch.fixed1071.metadata-reuse.independent-NON_NATIVE-controls-input.v1"||!same(id(input.reviewer.raw),input.reviewer.pin)||!same(id(input.fixture_builder.raw),input.fixture_builder.pin))throw Error("complete control SOURCE identities");
const build=new Function(input.fixture_builder.raw+"\nreturn createNonNativeFixed1071ReuseFixture;")(),review=new Function(input.reviewer.raw)();
const specs=[
["positive",null],
["unknown-reuse-status","actual verified publication "],
["missing-adjacent-read","reused publication has adjacent complete same-object readback "],
["failed-adjacent-read","reused publication has adjacent complete same-object readback "],
["wrong-adjacent-read-pin","reused publication has adjacent complete same-object readback "],
["preceding-read-is-not-following","reused publication has adjacent complete same-object readback "],
["duplicate-canonical-state","one original canonical journal state per whole object"],
["wrong-last-role","canonical journal preserves final role and whole identity "],
["missing-reuse-marker","canonical final-role reuse evidence "],
["false-reuse-marker","canonical final-role reuse evidence "],
["wrong-canonical-identity","canonical journal preserves final role and whole identity "],
["truthy-string-reuse-marker","canonical final-role reuse evidence "],
["present-false-fresh-marker","canonical final-role reuse evidence "],
["present-null-fresh-marker","canonical final-role reuse evidence "]
];
const cases=[],stable=[];
for(const[variant,refusalPrefix]of specs){
 const fixture=build(U,git,variant),objects=new Map(fixture.complete_metadata_objects.map(x=>[x.blob_sha,x.raw])),reads=[];
 if(objects.has(fixture.forbidden_payload_locator.blob_sha))throw Error("synthetic payload must not be in the metadata read capability");
 const deps={identity:U.identity,gitBlob:git,parseLossless,readRaw:async sha=>{if(!objects.has(sha))throw Error("NON_NATIVE forbidden payload or unknown metadata read "+sha);const raw=objects.get(sha);reads.push({blob_sha:sha,...U.identity(raw)});return raw;}};
 let report=null,completeError=null;
 try{report=await review(fixture.packet,deps);}catch(error){completeError={name:error?.name,message:error?.message,complete_stack:error?.stack,original_thrown_value_type:typeof error};}
 const observed=report?"RETURNED_PASS":"REJECTED";
 const counts=report?{checks:report.checks,whole_metadata_reads:report.complete_metadata_reads.length,payload_roles:report.payload_publication_events,reused_roles:report.payload_reused_publication_events,fresh_roles:report.payload_fresh_publication_events,canonical_objects:report.distinct_publication_objects,closing_roles:report.closing_metadata_publications}:null;
 const positiveCounts=report&&report.status==="PASS_COMPLETE_ACTUAL_BYTE_PUBLICATION_METADATA_ONLY"&&counts.whole_metadata_reads===12&&counts.payload_roles===9&&counts.reused_roles===2&&counts.fresh_roles===7&&counts.canonical_objects===10&&counts.closing_roles===2&&report.source_only_metadata_replay===true&&report.actual_payload_or_job_log_reread_by_this_review===false&&report.full_application_qualified===false;
 const matched=refusalPrefix?observed==="REJECTED"&&completeError.name==="Error"&&completeError.message.startsWith(refusalPrefix):!!positiveCounts;
 const summary={variant,expected:refusalPrefix?"REJECTED_AT_DECLARED_METADATA_BOUNDARY":"PASS_SYNTHETIC_FULL_METADATA",observed,expected_refusal_prefix:refusalPrefix,actual_refusal:completeError?{name:completeError.name,message:completeError.message}:null,full_metadata_reads:reads.length,counts,passed:matched};
 stable.push(summary);
 cases.push({summary,complete_synthetic_fixture:fixture,complete_metadata_read_ledger:reads,complete_reviewer_return:report,complete_exception:completeError});
}
const semantic={
schema:"heptatorch.fixed1071.metadata-reuse.independent-NON_NATIVE-control-semantics.v1",
status:stable.every(r=>r.passed)?"PASS_ALL_NON_NATIVE_REUSE_BOUNDARIES":"CONFIRMED_SOURCE_REUSE_BOUNDARY_REJECTION_GAP",
complete_reviewer:input.reviewer.pin,complete_fixture_builder:input.fixture_builder.pin,
controls:stable.length,passed_controls:stable.filter(r=>r.passed).length,complete_control_observations:stable,
actual_original_metadata_reads:0,actual_payload_or_job_log_reads:0,actual_receiver_or_codec_calls:0,actual_TOOL_calls:0,actual_STARTs:0,native_or_Torch_calls:0,refs_written:false
};
return{schema:"heptatorch.fixed1071.metadata-reuse.independent-NON_NATIVE-complete-controls.v1",status:semantic.status,complete_semantic_result:semantic,complete_executions:cases,scope:"All data and IO in these controls are explicitly synthetic and local. Exact unmodified reviewer source is called; no actual receiver, payload, job log, Git API or START is available. Full exceptions are retained separately from deterministic semantic observations."};
}
