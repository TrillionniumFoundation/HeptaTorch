function reviewFixed1071ReuseSourceAndEvidence(I,U,git,parseLossless){
"use strict";
const checks=[],pin=raw=>({blob_sha:git(raw),...U.identity(raw)}),same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("independent W9 reuse SOURCE peer: "+label);}
function equal(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const A=Object.keys(a).sort(),B=Object.keys(b).sort();return A.length===B.length&&A.every((k,i)=>k===B[i]&&equal(a[k],b[k]));}
for(const x of I.complete_inputs){need(I[x.role]&&typeof I[x.role].raw==="string"&&same(I[x.role].pin,x.pin)&&same(pin(I[x.role].raw),x.pin),"whole independent input "+x.role);}
const parse=role=>parseLossless(I[role].raw).value;
const d=parse("derivation"),strictDelta=parse("strict_delta"),old=I.old.raw,v2=I.new.raw,final=I.strict.raw;
need(d.complete_four_forward_inverse_edits.length===4&&same(d.complete_before,I.old.pin)&&same(d.complete_after,I.new.pin),"exact original four-edit endpoints");
let current=old;
for(let i=0;i<4;i++){const e=d.complete_four_forward_inverse_edits[i];need(e.ordinal===i&&e.complete_before_raw===current,"complete original step beforeimage "+i);need(e.character_offset===current.indexOf(e.before_fragment)&&current.indexOf(e.before_fragment,e.character_offset+e.before_fragment.length)<0,"unique declared original step offset "+i);const after=current.slice(0,e.character_offset)+e.after_fragment+current.slice(e.character_offset+e.before_fragment.length);need(after===e.complete_after_raw,"complete original step afterimage "+i);need(after.slice(0,e.character_offset)+e.before_fragment+after.slice(e.character_offset+e.after_fragment.length)===current,"whole original step inverse "+i);current=after;}
need(current===v2&&d.whole_inverse_restores_original===true&&d.original_receiver_sources_changed===false&&d.actual_execution_repeated===false,"entire original four-edit output and unchanged receiver scope");
for(const e of d.complete_four_forward_inverse_edits.slice().reverse())current=current.slice(0,e.character_offset)+e.before_fragment+current.slice(e.character_offset+e.after_fragment.length);
need(current===old,"complete original reviewer restored through all four inverse edits");
const e=strictDelta.one_edit;
need(strictDelta.complete_before_raw===v2&&strictDelta.complete_after_raw===final&&same(strictDelta.complete_before,I.new.pin)&&same(strictDelta.complete_after,I.strict.pin),"complete fifth-edit endpoints");
need(e.before_fragment==='!!state.reused_after_full_readback===(event.status==="PASS_REUSED_AFTER_ENTIRE_READBACK")'&&e.after_fragment==='(event.status==="PASS_REUSED_AFTER_ENTIRE_READBACK"?state.reused_after_full_readback===true:!Object.prototype.hasOwnProperty.call(state,"reused_after_full_readback"))',"precise truthiness-to-typed-marker expression");
need(e.character_offset===v2.indexOf(e.before_fragment)&&v2.indexOf(e.before_fragment,e.character_offset+e.before_fragment.length)<0,"unique strict-marker expression offset");
need(v2.slice(0,e.character_offset)+e.after_fragment+v2.slice(e.character_offset+e.before_fragment.length)===final,"complete strict forward image");
need(final.slice(0,e.character_offset)+e.before_fragment+final.slice(e.character_offset+e.after_fragment.length)===v2&&strictDelta.whole_inverse_proved===true,"complete strict inverse image");
need(strictDelta.original_4edit_package_preserved===true&&strictDelta.all_actual_metadata_unchanged===true&&strictDelta.actual_receiver_reexecuted===false,"fifth edit preserves published four-edit history and actual evidence");
need(final.startsWith("async function verifyFixed1071WindowMetadata(packet,deps) {")&&final.trimEnd().endsWith("return verifyFixed1071WindowMetadata;"),"same complete reader entry and return");
need(equal([...new Set([...final.matchAll(/deps\.([A-Za-z_][A-Za-z_0-9]*)/g)].map(m=>m[1]))].sort(),["gitBlob","identity","parseLossless","readRaw"]),"source has only the four original metadata dependencies");
for(const needle of [
'const fresh=e.status==="PASS_ENTIRE_REMOTE_READBACK",reused=e.status==="PASS_REUSED_AFTER_ENTIRE_READBACK";',
'r&&r.ordinal===k+1&&r.operation==="complete_read"&&r.status==="PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES"&&same(pin(r.pin),pin(e.result))',
'!stateBySHA.has(state.expected_git_blob_sha)',
'stateBySHA.size===lastRoleBySHA.size',
'state.label===label&&state.status==="COMPLETE_LOCATOR_ONLY"',
'same(pin(state.result),pin(last))&&same(state.identity,id(last))',
'state.result.complete_remote_readback_verified===true&&state.complete_raw_utf8===null',
'freshPublications+reusedPublications===publications.length-2'
])need(final.includes(needle),"complete mandatory boundary "+needle);
const input=parse("actual_input"),report=parse("root_result"),ready=parse("ready"),failure=parse("old_failure"),counter=parse("counterexample"),controls=parse("controls_result"),semantic=parse("controls_semantic");
need(I.actual_W9_publication==="7080854ae71924db4f08d03dd1094a75b3a7c38f"&&input.window===9&&input.original_run===50555634386,"fixed published W9 actual metadata context");
need(report.status==="PASS_COMPLETE_ACTUAL_BYTE_PUBLICATION_METADATA_ONLY"&&report.window===9&&report.checks===1173&&report.complete_metadata_reads.length===63&&report.original_part_count===32&&report.finished_original_file_count===9,"unchanged original actual metadata status and population");
need(report.complete_payload_publications.length===78&&report.payload_publication_events===76&&report.payload_fresh_publication_events===56&&report.payload_reused_publication_events===20&&report.distinct_publication_objects===73&&report.closing_metadata_publications===2,"all actual role counts and distinct canonical objects");
need(report.actual_payload_or_job_log_reread_by_this_review===false&&report.native_or_Torch_executed===false&&report.numerical_semantics_checked===false&&report.full_application_qualified===false,"actual metadata result keeps its original byte-only scope");
const states=new Map(),last=new Map();
for(const s of input.complete_publication_states){need(!states.has(s.expected_git_blob_sha),"actual canonical SHA is unique "+s.expected_git_blob_sha);states.set(s.expected_git_blob_sha,s);}
for(const p of report.complete_payload_publications)last.set(p.blob_sha,p);
need(states.size===73&&last.size===73,"complete actual canonical cardinality");
for(const[sha,p]of last){const s=states.get(sha),label=p.path.slice(input.publication_prefix.length+1);need(s&&s.label===label&&s.status==="COMPLETE_LOCATOR_ONLY"&&same(s.result,p)&&s.identity.bytes===p.bytes&&s.identity.sha256===p.sha256&&s.result.complete_remote_readback_verified===true&&s.complete_raw_utf8===null,"actual canonical complete final-role record "+sha);}
for(const p of report.complete_payload_publications)need(same(states.get(p.blob_sha).result,p),"actual role shares exactly its complete canonical object "+p.path);
need(input.complete_publication_states.filter(s=>s.reused_after_full_readback===true).length===20&&input.complete_publication_states.filter(s=>!Object.prototype.hasOwnProperty.call(s,"reused_after_full_readback")).length===53,"actual20 exact booleans and53 absent fields");
need(failure.error.name==="Error"&&failure.error.message==="actual verified publication 32"&&failure.actual_executor_repeated===false&&failure.actual_payload_or_log_reread===false,"complete original actual reader failure is preserved without reclassifying the native run");
need(counter.status==="CONFIRMED_SOURCE_TRUTHY_NON_BOOLEAN_REUSE_MARKER_ACCEPTED"&&same(counter.complete_current_reviewer,I.new.pin)&&counter.complete_synthetic_counterexample.variant==="truthy-string-reuse-marker"&&counter.complete_synthetic_counterexample.status==="RETURNED_PASS","complete independent v2 type counterexample retained");
need(counter.actual_original_W9_evidence_modified===false&&counter.original_root_actual_metadata_PASS_reclassified===false&&counter.actual_TOOL_calls===0&&counter.actual_payload_or_log_reads===0&&counter.actual_STARTs===0,"counterexample remains synthetic and does not change actual W9 data");
need(ready.original_actual_result_status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&ready.independent_review==="PENDING"&&ready.NON_NATIVE_counterfactual_controls_executed===false,"published v2 Ready retains its original pending-peer scope");
need(controls.status==="PASS_ALL_NON_NATIVE_REUSE_BOUNDARIES"&&equal(controls.complete_semantic_result,semantic)&&semantic.controls===14&&semantic.passed_controls===14,"entire final strict control result and deterministic semantic record");
need(same(semantic.complete_reviewer,I.strict.pin)&&same(semantic.complete_fixture_builder,I.fixture_builder.pin),"controls use the exact final Root source and whole independent fixture builder");
need(controls.complete_executions.length===14&&semantic.complete_control_observations.length===14&&new Set(semantic.complete_control_observations.map(x=>x.variant)).size===14,"all complete distinct counterfactual executions retained");
for(let i=0;i<14;i++){
 const c=controls.complete_executions[i],s=semantic.complete_control_observations[i],f=c.complete_synthetic_fixture;
 need(equal(c.summary,s)&&s.passed===true&&s.full_metadata_reads===12,"exact complete control observation "+s.variant);
 need(f.schema==="NON_NATIVE.synthetic-fixed1071-metadata-fixture.v1"&&f.variant===s.variant&&f.packet.original_run==="NON_NATIVE_SYNTHETIC_METADATA_ONLY"&&f.packet.publication_prefix==="NON_NATIVE/SYNTHETIC_FIXED1071_REUSE","explicit entirely synthetic data context "+s.variant);
 need(f.actual_TOOL_calls===0&&f.actual_START_created===false&&f.actual_receiver_or_decoder_calls===0,"no actual capability in counterfactual "+s.variant);
 const map=new Map(f.complete_metadata_objects.map(x=>[x.blob_sha,x.raw]));
 need(map.size===12&&!map.has(f.forbidden_payload_locator.blob_sha)&&c.complete_metadata_read_ledger.length===12,"bounded complete metadata capability excludes payload "+s.variant);
 for(const x of c.complete_metadata_read_ledger)need(map.has(x.blob_sha)&&same(pin(map.get(x.blob_sha)),x),"whole synthetic metadata read "+s.variant+"/"+x.blob_sha);
 if(s.expected==="PASS_SYNTHETIC_FULL_METADATA")need(c.complete_exception===null&&c.complete_reviewer_return.status==="PASS_COMPLETE_ACTUAL_BYTE_PUBLICATION_METADATA_ONLY","positive full return retained");
 else need(c.complete_reviewer_return===null&&c.complete_exception.name==="Error"&&c.complete_exception.message===s.actual_refusal.message&&typeof c.complete_exception.complete_stack==="string"&&c.complete_exception.complete_stack.length>0,"entire deliberate exception retained "+s.variant);
}
need(semantic.actual_original_metadata_reads===0&&semantic.actual_payload_or_job_log_reads===0&&semantic.actual_receiver_or_codec_calls===0&&semantic.actual_TOOL_calls===0&&semantic.actual_STARTs===0&&semantic.native_or_Torch_calls===0&&semantic.refs_written===false,"all counterfactual controls remain NON_NATIVE");
return{
schema:"heptatorch.fixed1071.metadata-reuse.independent-SOURCE-review.v1",
status:"PASS_FOUR_ORIGINAL_EDITS_PLUS_STRICT_MARKER_FIX_WITH_ORIGINAL_V2_FINDING_PRESERVED",
scope:"Independent review of Root's new four-edit metadata reader and its one-expression strict-marker successor. The reviewer authored the earlier W9 carry SOURCE binding; that earlier producer and actual byte transport are not independently requalified here.",
complete_inputs:I.complete_inputs,
complete_original_reviewer:I.old.pin,
complete_published_v2_reviewer:I.new.pin,
complete_strict_reviewer:I.strict.pin,
original_forward_inverse_edits:4,
additional_exact_marker_edits:1,
all_complete_original_source_and_original_actual_failures_preserved:true,
original_actual_metadata_PASS_reclassified:false,
complete_independent_type_counterexample:I.counterexample.pin,
complete_final_controls:I.controls_result.pin,
complete_deterministic_controls:I.controls_semantic.pin,
NON_NATIVE_controls:14,
original_saved_W9_metadata_result:I.root_result.pin,
actual_W9_publication:I.actual_W9_publication,
actual_role_counts:{fresh_payload_roles:56,reused_payload_roles:20,closing_roles:2,total_roles:78,unique_canonical_objects:73,actual_boolean_markers:20,actual_absent_markers:53},
complete_checks:checks,
checks:checks.length,
original_payload_or_log_reads:0,
actual_receiver_or_decoder_reexecutions:0,
actual_STARTs:0,
native_or_Torch_or_numerical_qualifications:false,
refs_written:false
};
}
