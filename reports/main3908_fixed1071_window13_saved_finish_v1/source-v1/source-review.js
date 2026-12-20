async function reviewMain3908Window13SavedFinishSource(input,readSHA,captureFreshControls){
"use strict";
const cache=new Map(),reads=[],checks=[];
function need(v,m){if(!v)throw Error("W13 saved finish SOURCE review: "+m);checks.push(m);}
async function raw(pin,role){if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);const value=await readSHA(pin.blob_sha);if(typeof value!=="string")throw Error("whole SOURCE string required "+role);cache.set(pin.blob_sha,value);reads.push({role,complete_pin:pin});return value;}
const identityRaw=await raw(input.utilities.identity,"identity"),U=new Function(identityRaw)(),utf8Raw=await raw(input.utilities.utf8,"utf8"),UTF8=new Function(utf8Raw+";return createStrictUtf8();")(),gitRaw=await raw(input.utilities.git,"git"),G=new Function(gitRaw+";return createReceiptGitBlobIdentity;")()(UTF8),git=s=>G.gitBlob(UTF8.encode(s)),jsonRaw=await raw(input.utilities.json,"json"),parseJSON=new Function(jsonRaw)();
const eq=(a,b)=>{if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));};
const id=p=>({bytes:p.bytes,sha256:p.sha256});
function verify(s,p,label){need(eq(U.identity(s),id(p))&&git(s)===p.blob_sha,"entire immutable SOURCE "+label);return s;}
for(const[k,p]of Object.entries(input.utilities))verify(await raw(p,"utility/"+k),p,k);
need(input.schema==="heptatorch.main3908.window13.saved-finish-source-review-input.v1"&&input.source_only===true,"fixed SOURCE review input");
const source={};for(const[k,p]of Object.entries(input.programs))source[k]=verify(await raw(p,"program/"+k),p,k);
const profile=parseJSON(source.profile).value,actualInput=parseJSON(source.pending_input).value;
need(actualInput.complete_GO===null&&actualInput.execution_start===null&&eq(actualInput.complete_profile,input.programs.profile),"actual GO/START absent and profile bound");
const allowed=new Map();for(const p of [...Object.values(input.utilities),...Object.values(input.programs),...Object.values(profile.original_sources),...Object.values(profile.programs),...Object.values(profile.fixed)])allowed.set(p.blob_sha,p);
const readSource=async p=>{const known=allowed.get(p.blob_sha);need(known&&eq(id(p),id(known)),"SOURCE-only fixed read allowlist");return verify(await raw(p,"loader-source"),p,"loader-source");};
let actualTools=0,stateWrites=0;
const forbidden=async()=>{actualTools++;throw Error("SOURCE review forbids all actual tools");};
const prepared=await new Function(source.loader+";return prepareMain3908Window13SavedFinish;")()(actualInput,{readSource,tools:{mcp__codex_apps__github_fetch_blob:forbidden,mcp__codex_apps__github_create_blob:forbidden},state:{get:()=>undefined,set:()=>{stateWrites++;throw Error("SOURCE state write forbidden");}}});
const pending=prepared.requirements(actualInput);
need(actualTools===0&&stateWrites===0&&prepared.actual_plan_admit_calls_during_preparation===0&&prepared.actual_payload_reads_during_preparation===0&&prepared.original_stream_calls_during_preparation===0&&prepared.actual_START_created===false,"preparation performs no actual admission, payload, state, stream or START");
need(pending.status==="HOLD_NEW_PUBLISHED_GO_AND_DURABLE_START_REQUIRED"&&pending.reuse_saved_part_indexes===108&&pending.reuse_saved_whole_files===70&&pending.remaining_file_ordinals.length===21&&pending.required_saved_raw_part_ordinals.length===24&&eq(pending.outgoing_part_ordinals,[1144]),"exact remaining byte-only scope");
const executor=source.executor,context=source.context,loader=source.loader;
for(const text of ["await readMetadata(input.complete_GO","await readMetadata(input.execution_start","await IO.claim(guard)","C.Plan.admit(","VERIFY108_SAVED_INDEXES_AND5_ORIGINAL_PRIORS","VERIFY70_COMPLETE_EXISTING_WHOLE_RECEIPTS","Window.finalizeFile(token,ordinal,rows","Context.decorate(raw,base,provenance","complete-new-payload-IO","complete-new-terminal"])need(executor.includes(text),"complete execution interface "+text);
const sequence=["await readMetadata(input.complete_GO","await readMetadata(input.execution_start","await IO.claim(guard)","C.Plan.admit(","VERIFY108_SAVED_INDEXES_AND5_ORIGINAL_PRIORS","VERIFY70_COMPLETE_EXISTING_WHOLE_RECEIPTS","Window.finalizeFile(token,ordinal,rows","complete-new-payload-IO","complete-new-terminal"].map(x=>executor.indexOf(x));
need(sequence.every((n,i)=>i===0||n>sequence[i-1]),"new START then original Plan, old metadata, new hashes and final terminal in order");
need(!executor.includes(".receiveWindow(")&&!executor.includes(".inflateZlib(")&&!executor.includes(".decodeChunks("),"no original window or compressed stream call");
need(loader.includes("Object.freeze({decodeBase64:allCodec.decodeBase64})")&&loader.includes('throw Error("W13 saved finish prohibits all compressed stream decoding")'),"only canonical Base64 decoding capability enters original finalizer");
need(executor.includes("expected.blob_sha!==profile.forbidden_original_unknown_receipt.blob_sha")&&executor.includes("raw===context.original_unknown_wanted_raw"),"old c952 is forbidden while original wanted raw is fully matched");
need(loader.includes('key.startsWith(input.namespace+":")')&&executor.includes('namespace="main3908-fixed1071:window13-saved-finish-v1"'),"old state namespaces unavailable");
need(executor.includes('retained.set(label,packed);')&&executor.indexOf("retained.set(label,packed);")<executor.indexOf("IO.capture(label,Capture.unpack(packed))"),"local full capture precedes external capture");
need(executor.includes("additional_failure_Git_IO_attempted:false")&&executor.includes("rawPrimaryThrow=error;primaryThrown=true"),"primary throw retained before secondary capture and no failure publication");
need(context.includes('raw.slice(0,-2)+')&&context.includes('git(out)!==forbidden.blob_sha'),"new receipt append retains original prefix and differs from original unknown");
for(const role of ["context_correction","loader_correction"]){
 const delta=parseJSON(source[role]).value;let value=delta.complete_before;
 for(const e of delta.edits){need(value.split(e.before).length===2,"unique forward source correction "+role);value=value.replace(e.before,e.after);}
 need(value===delta.complete_after,"entire corrected source "+role);
 for(const e of delta.edits.slice().reverse()){need(value.split(e.after).length===2,"unique reverse source correction "+role);value=value.replace(e.after,e.before);}
 need(value===delta.complete_before,"entire initial source and failure retained "+role);
 need(delta.complete_after===source[role==="context_correction"?"context":"loader"],"exact final production correction "+role);
}
need(eq(id(input.programs.context),id(profile.programs.context))&&input.programs.context.blob_sha===profile.programs.context.blob_sha&&eq(id(input.programs.executor),id(profile.programs.executor))&&input.programs.executor.blob_sha===profile.programs.executor.blob_sha,"reviewed executable sources are profile sources");
const controlSource={identity:identityRaw,utf8:utf8Raw,json:jsonRaw,git:gitRaw,capture:source.capture,context:source.context,executor:source.executor,codec:await readSource(profile.original_sources.codec),streamsha:await readSource(profile.original_sources.streamsha),window:await readSource(profile.original_sources.window),collection_join:await readSource(profile.original_sources.collection_join)};
const controls=await new Function(source.controls+";return checkMain3908Window13SavedFinishNonNative;")()(controlSource);
if(captureFreshControls)await captureFreshControls(controls);
const originalControls=parseJSON(source.controls_result).value;
function controlProjection(value){return{schema:value.schema,status:value.status,checks:value.checks,complete_checks:value.complete_checks,case_count:value.case_count,cases:value.complete_cases.map(c=>({name:c.name,explicit_NON_NATIVE:c.explicit_NON_NATIVE,read_count:c.read_count??null,publication_count:c.publication_count??null,fake_read_calls:c.fake_read_calls??null,fake_claim_calls:c.fake_claim_calls??null,Plan_admit_calls:c.Plan_admit_calls??null,primary_type:c.complete_return?.complete_original_error?.type??null,actual_START_created:c.actual_START_created??null,real_Git_calls:c.real_Git_calls})),original_actual_payloads_read:value.original_actual_payloads_read,original_compressed_stream_decodes:value.original_compressed_stream_decodes,actual_GO_or_START_created:value.actual_GO_or_START_created,real_Git_calls:value.real_Git_calls,native_or_Torch_executed:value.native_or_Torch_executed};}
const projection=controlProjection(controls);
need(eq(projection,controlProjection(originalControls))&&controls.checks===62&&controls.case_count===16,"all16 focused NON_NATIVE controls and62 assertions repeat");
need(controls.original_actual_payloads_read===0&&controls.original_compressed_stream_decodes===0&&controls.actual_GO_or_START_created===false&&controls.real_Git_calls===0,"no actual data or execution in SOURCE controls");
const result={schema:"heptatorch.main3908.window13.saved-finish-source-review.v1",status:"PASS_COMPLETE_SOURCE_AND_FOCUSED_NON_NATIVE_ONLY",source_checks:checks.length,complete_source_checks:checks,complete_context:prepared.complete_source_context,complete_pending:pending,complete_control_assertions:projection,complete_saved_author_control_capture:input.programs.controls_result,fresh_control_capture_comparison:"Complete assertion/case projection repeats; original and fresh full Error stacks remain distinct execution captures, not normalized or claimed byte-identical.",complete_immutable_reads:reads,all12_original_sources:profile.original_sources,all_original_limits:profile.unchanged_limits,complete_original_failure_publication:profile.original_failure_publication,remaining_whole_files:21,remaining_raw_bytes:2294537,remaining_raw_part_reads:24,whole_scope_after_future_success:{original_files:934,original_bytes:211934717,parts:1145},unchanged_original_CollectionJoin:true,unchanged_original_Plan_and_Window:true,source_state_writes:stateWrites,actual_tool_calls:actualTools,original_Plan_admit_calls:0,actual_payload_reads:0,actual_stream_inflate_calls:0,actual_GO_or_START_created:false,old_c952_CREATE_calls:0,old_W13_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",native_or_Torch_executed:false,numerical_qualification:false,refs_written:false};
return result;
}
