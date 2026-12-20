function reviewFixed1071BoundedReadCapture(input,U){
"use strict";
const checks=[],need=(v,m)=>{if(!v)throw Error("bounded read capture peer: "+m);checks.push(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=x=>U.identity(x);
const d=input.complete_documents;need(input.schema==="heptatorch.main3908.fixed1071.read-capture-independent-peer-input.v1","exact finite input");
for(const[name,row]of Object.entries(d))need(typeof row.raw==="string"&&eq(id(row.raw),{bytes:row.pin.bytes,sha256:row.pin.sha256}),"entire frozen input "+name);
const old=d.before.raw,now=d.after.raw,delta=JSON.parse(d.delta.raw),a=JSON.parse(d.original_profile.raw),b=JSON.parse(d.current_profile.raw),r=JSON.parse(d.observed.raw),e=JSON.parse(d.pending_equivalence.raw);
need(old===delta.complete_before&&now===delta.complete_after&&eq(delta.before,id(old))&&eq(delta.after,id(now)),"complete delta is exactly both independently read source bodies");
const x=delta.edit;need(old.indexOf(x.before)===x.at&&old.split(x.before).length===2&&old.replace(x.before,x.after)===now,"unique exact complete forward source edit");
need(now.split(x.after).length===2&&now.replace(x.after,x.before)===old&&now.slice(x.at,x.at+x.after.length)===x.after&&now.slice(0,x.at)+x.before+now.slice(x.at+x.after.length)===old,"complete global and coordinate inverses");
need(!/[^\x00-\x7f]/.test(old)&&!/[^\x00-\x7f]/.test(now),"source coordinates are byte coordinates");
const start=" try{\n",catchAt=x.after.indexOf("\n }catch(error){\n");
need(x.after.startsWith(start)&&catchAt>start.length,"only a try/catch wraps the original validation block");
const inner=x.after.slice(start.length,catchAt).split("\n").map(line=>{need(line.startsWith("  "),"one additional indentation level only");return line.slice(1);}).join("\n");
need(inner===x.before,"every original content/type/SHA/Git predicate and success return is byte-identical after unindent");
need(x.after.slice(catchAt)==='\n }catch(error){\n  event.status="FAILED_READBACK";event.error=String(error);\n  event.complete_tool_response=result;\n  throw error;\n }',"failure catch saves full response and rethrows the same error object");
need(old.slice(old.indexOf("async function publish("))===now.slice(now.indexOf("async function publish(")),"entire publish/unknown-create/read-only-probe/snapshot body unchanged");
need(old.slice(0,x.at)===now.slice(0,x.at),"original bounds, fixed fetch endpoint and fetch-throw branch unchanged");
for(const token of ['pin.bytes<=16777216','identity.bytes<=16777216','previous&&previous.status!=="COMPLETE"','UNKNOWN_OR_FAILED_READ_ONLY_PROBE_REQUIRED','complete_remote_readback_verified===true'])
 need(now.includes(token),"unchanged exact publication boundary "+token);
need(now.includes('function snapshot(){return JSON.parse(JSON.stringify(events));}'),"snapshot retains a detached whole event graph");
need(eq(Object.keys(a),Object.keys(b))&&Object.keys(a.complete_sources).length===12&&eq(Object.keys(a.complete_sources),Object.keys(b.complete_sources)),"same complete twelve-source profile shape");
const reverted=JSON.parse(JSON.stringify(b));reverted.complete_sources.bounded_publication=a.complete_sources.bounded_publication;
need(eq(reverted,a),"only one of twelve complete source pins changes; all other profile fields unchanged");
for(const[name,p]of Object.entries(a.complete_sources))if(name!=="bounded_publication")need(eq(p,b.complete_sources[name]),"entire unchanged original source pin "+name);
need(eq({bytes:a.complete_sources.bounded_publication.bytes,sha256:a.complete_sources.bounded_publication.sha256},id(old))
 &&eq({bytes:b.complete_sources.bounded_publication.bytes,sha256:b.complete_sources.bounded_publication.sha256},id(now))
 &&a.complete_sources.bounded_publication.blob_sha===d.before.pin.blob&&b.complete_sources.bounded_publication.blob_sha===d.after.pin.blob,"old and new full bounded bodies are pinned exactly");
need(eq(a.limits,b.limits)&&a.limits.raw_part_bytes===675000&&a.limits.maximum_encoded_characters_per_window===4194304&&a.limits.maximum_window_original_file_references_bytes===67108864&&a.limits.maximum_window_files_including_metadata===256,"all original raw/encoded/file budgets unchanged");
need(eq({bytes:b.complete_sources.executor.bytes,sha256:b.complete_sources.executor.sha256},id(d.executor.raw)),"complete unchanged executor is the declared source");
for(const token of ["complete_IO_before_failure_export:publication.snapshot()",'store("R1071:WINDOW_FAILURE_PENDING:"+n,{complete_raw:raw,complete_identity:U.identity(raw)})','publication.publish(raw,"window-"+n+"/complete-failure.json")',"throw error;"])
 need(d.executor.raw.includes(token),"original executor failure storage interface "+token);
need(r.status==="PASS_FINITE_FAILURE_RESPONSE_PRESERVATION_AND_UNCHANGED_EXPORT_ONLY"&&r.checks===62&&r.complete_checks.length===62,"complete recorded62 source protocol controls bound");
need(eq(r.before,id(old))&&eq(r.after,id(now))&&eq(r.executor,id(d.executor.raw)),"all three complete observed control source identities match");
need(r.actual_Git_requests===0&&r.actual_Git_writes===0&&r.actual_original_windows===0&&r.actual_native_or_Torch_executed===false&&r.original_failure_reclassified===false,"recorded controls are explicitly non-native and perform no real I/O");
need(r.complete_synthetic_runtime_stacks_retained===true&&r.whole_control_runtime_stack_byte_stability_claimed===false,"entire synthetic stacks retained without cross-run stability claim");
const controls=r.complete_controls;need(controls.length===8&&controls.every(c=>c.explicit_non_native===true),"all eight complete recorded control scenarios preserved");
for(const c of controls.filter(c=>c.kind==="valid"))need(c.complete_journal.length===1&&c.complete_journal[0].status==="PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES","complete success journal "+c.pin.bytes);
for(const kind of ["tool-error","null-content","SHA-length","Git-identity"]){
 const c=controls.find(c=>c.kind===kind);need(c&&c.original_error===c.current_error&&c.complete_current_journal.length===1,"same exact old refusal "+kind);
 need(c.complete_current_journal[0].status==="FAILED_READBACK"&&c.complete_current_journal[0].error===c.current_error&&eq(c.complete_current_journal[0].complete_tool_response,c.complete_original_tool_response),"entire original failed response in detached journal "+kind);
}
const c=controls.find(c=>c.kind==="existing_executor_failure_publication"),saved=JSON.parse(c.complete_saved_failure_payload.raw),returned={...c.complete_returned_failure};delete returned.complete_failure;
need(eq(saved,returned),"entire original executor failure publication is exactly its returned body before the locator");
need(saved.status==="FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED"&&c.synthetic_read_calls===5&&c.mock_failure_publications===1&&c.decoder_calls===0&&c.finalizer_calls===0&&c.actual_Git_requests===0&&c.actual_Git_writes===0&&c.actual_original_window_started===false,"fixed synthetic executor reaches only failure save, never decoder or actual START");
const captured=saved.complete_IO_before_failure_export.filter(row=>row.status==="FAILED_READBACK");
need(captured.length===1&&captured[0].complete_tool_response.structuredContent.error==="complete original body absent"&&captured[0].complete_tool_response.content[0].text==="EXPLICIT_NONNATIVE_EXECUTOR_RESPONSE","complete missing-body response survives original executor snapshot and serialization");
need(saved.unknown_create_outcomes_require_read_only_probe===true&&saved.no_decoder_or_mutation_retried===true&&saved.originalZIP_or_TAR_redecoded===false,"all original failure/unknown-create boundaries retained");
need(d.control.raw.includes('rows[0].complete_tool_response.detached_control=true;')&&d.control.raw.includes('!b.p.snapshot()[0].complete_tool_response.detached_control'),"recorded control explicitly exercises snapshot detachment");
need(e.status==="PASS_COMPLETE_PENDING_OUTPUT_IDENTICAL_EXCEPT_FIXED_SOURCE_PROFILE_IDENTITIES"&&e.plan_checks===18443
 &&eq(e.exact_allowed_changes,["complete_profile","complete_source_identities.bounded_publication","complete_result.complete_input_identity"])
 &&e.original_log_reads===0&&e.original_stream_decodes===0&&e.original_byte_publications===0&&e.actual_original_window_started===false,"root pending equivalence is kept as a separately scoped complete receipt");
need(eq({bytes:e.complete_new_profile.bytes,sha256:e.complete_new_profile.sha256},id(d.current_profile.raw))&&eq({bytes:e.complete_changed_source.bytes,sha256:e.complete_changed_source.sha256},id(now)),"pending equivalence names exact new sources");
new Function(now+";return createMain3908Fixed1071BoundedPublication;")();
return{schema:"heptatorch.main3908.fixed1071.read-capture-independent-source-peer.v1",status:"PASS_FINITE_COMPLETE_READ_CAPTURE_SOURCE_INTERFACES_ONLY",
 complete_inputs:Object.fromEntries(Object.entries(d).map(([n,x])=>[n,x.pin])),checks,check_count:checks.length,
 complete_source_delta_inverse_verified:true,all_original_predicates_and_budgets_unchanged:true,all_other11_profile_sources_unchanged:true,
 exact_old_error_and_rethrow_preserved:true,complete_failure_response_reaches_original_executor:true,
 original62_controls_reexecuted:false,original18443_plan_reexecuted:false,complete1MiB_pending_outputs_independently_reread:false,
 actual_Git_requests_inside_review:0,actual_original_window_started:false,actual_payload_or_archive_read:false,production_changed:false,refs_modified:false};
}