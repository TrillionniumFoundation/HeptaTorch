async function reviewWindow13SavedFinishIndependent(I,R,U,T,G,captureFresh){
"use strict";
const checks=[],cuts=[],sourceRows=I.complete_sources,pins=Object.fromEntries(sourceRows.map(r=>[r.role,r]));
function need(v,m){if(!v){const e=Error("W13 independent SOURCE peer: "+m);e.complete_checks=checks.slice();throw e;}checks.push(m);}
function eq(a,b){if(Object.is(a,b))return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));}
const ident=p=>({bytes:p.bytes,sha256:p.sha256}),pin=p=>({blob_sha:p.blob_sha,...ident(p)}),git=s=>G.gitBlob(T.encode(s)),range=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i);
need(I.schema==="heptatorch.main3908.window13.saved-finish-independent-peer-input.v1"&&I.scope==="SOURCE_AND_PRESERVED_METADATA_ONLY","fixed SOURCE-only input");
need(sourceRows.length===45&&new Set(sourceRows.map(r=>r.role)).size===45&&new Set(sourceRows.map(r=>r.blob_sha)).size===45,"45 complete unique inputs and deterministic roles");
need(eq(Object.keys(R),sourceRows.map(r=>r.role)),"complete raw dictionary inserted in fixed input order");
for(const row of sourceRows){need(typeof R[row.role]==="string"&&eq(U.identity(R[row.role]),ident(row)),"whole bytes/SHA "+row.role);need(git(R[row.role])===row.blob_sha,"whole Git identity "+row.role);need(!I.forbidden_direct_reads.includes(row.blob_sha),"no forbidden direct source read "+row.role);}
const parseJSON=new Function(R["original/json"])();
const parsed={};function json(role){if(!Object.hasOwn(parsed,role)){const v=parseJSON(R[role]);need(v.stats.complete_parse&&v.stats.duplicate_keys_rejected&&v.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless JSON "+role);parsed[role]=v.value;}return parsed[role];}
const P=json("new/profile"),input=json("new/input"),A=json("author_ready"),AR=json("author_roster"),old=json("fixed/actual_profile"),plan=json("fixed/plan"),ready=json("fixed/actual_ready"),go=json("fixed/old_GO"),start=json("fixed/old_start"),oldInput=json("fixed/old_actual_input"),fail=json("fixed/original_failure"),returned=json("fixed/original_return"),wr=json("fixed/window_result"),env=json("fixed/original_capture"),capture=env.complete_value,probeEnv=json("fixed/probe404"),probe=probeEnv.complete_value,planMap=json("fixed/plan_input_map");
need(P.original_failure_publication===I.original_failure_publication&&I.original_failure_publication==="7041008370e05475f330ed3e0e62220f6f0e0df7","immutable failed publication preserved");
need(eq(P.original_sources,old.complete_sources)&&eq(P.unchanged_limits,old.limits),"all twelve original sources and all original limits identical");
need(Object.keys(P.original_sources).length===12&&Object.keys(P.programs).length===5&&Object.keys(P.fixed).length===12,"complete source/program/metadata populations");
for(const[k,v]of Object.entries(P.original_sources))need(eq(pin(v),pin(pins["original/"+k])),"original source whole pin "+k);
for(const[k,v]of Object.entries(P.programs))need(eq(pin(v),pin(pins[["context","executor"].includes(k)?"new/"+k:"program/"+k])),"program whole pin "+k);
for(const[k,v]of Object.entries(P.fixed))need(eq(pin(v),pin(pins["fixed/"+k])),"fixed metadata whole pin "+k);
need(eq(P.unchanged_limits,{raw_part_bytes:675000,canonical_base64_characters:900000,complete_chunk_characters:16384,maximum_stream_bytes:1048576,maximum_encoded_characters_per_window:4194304,maximum_window_original_file_references_bytes:67108864,maximum_window_files_including_metadata:256,maximum_log_bytes:16777216,whole_file_aggregate_allocated:false,all_originals_aggregate_allocated:false}),"unchanged 675k/900k/1MiB/4MiB/64MiB/256/16MiB limits");
need(eq(P.scope,{prior_index_count:108,reused_whole_files:70,new_whole_files:21,remaining_file_ordinals:range(913,933),raw_part_ordinals:range(1120,1143),outgoing_part_ordinals:[1144],stream_inflate_calls_authorized:0,old_window_calls_authorized:0,original_log_reads_authorized:0}),"exact new SOURCE scope");
need(input.complete_GO===null&&input.execution_start===null&&input.namespace==="main3908-fixed1071:window13-saved-finish-v1"&&eq(input.complete_profile,pin(pins["new/profile"])),"pending input does not contain authorization or START");
need(A.status==="SOURCE_READY_ACTUAL_HOLD_ROOT_GO_AND_NEW_START_REQUIRED"&&A.independent_peer_status==="PENDING_AUX_SEPARATE_REVIEW"&&A.actual_execution_performed===false,"author SOURCE/pending peer history unchanged");
need(eq(A.publication_roster,pin(pins.author_roster))&&AR.listed_files===15&&AR.complete_files.length===15&&A.total_paths_including_ready_and_roster===17,"final author Ready and all15-file roster association");
const productionRoles=["new/context","new/executor","new/loader","new/profile","new/input"];
need(A.complete_production.length===5&&AR.new_production_files===5&&AR.original_source_files_modified===0,"five new files; no original-source mutation");
for(let i=0;i<5;i++)need(eq(A.complete_production[i],AR.complete_files[i])&&eq(pin(A.complete_production[i]),pin(pins[productionRoles[i]])),"final candidate whole identity "+productionRoles[i]);
for(const r of AR.complete_files)need(sourceRows.some(s=>eq(pin(s),pin(r))),"whole author roster body read "+r.path);
for(const key of ["source_publication","actual_GO","actual_START","actual_result"])need(A.actual_interface[key]===null,"author actual field still null "+key);
need(eq(A.limits,P.unchanged_limits)&&A.original_unknown_receipt_CREATE_not_retried&&A.original_readonly404_preserved,"final author retains limits and original UNKNOWN boundary");
const correctionRows=[];
for(const [role,target,count]of [["author/context_correction","new/context",2],["author/loader_correction","new/loader",1]]){
 const c=json(role);need(c.edits.length===count&&c.complete_after===R[target],"whole correction afterimage "+role);
 let forward=c.complete_before;
 for(let i=0;i<c.edits.length;i++){const e=c.edits[i];need(e.before!==e.after&&forward.split(e.before).length===2,"unique exact edit "+role+"/"+i);forward=forward.replace(e.before,e.after);}
 need(forward===c.complete_after,"entire correction forward "+role);
 let reverse=forward;for(let i=c.edits.length-1;i>=0;i--){const e=c.edits[i];need(reverse.split(e.after).length===2,"unique exact inverse "+role+"/"+i);reverse=reverse.replace(e.after,e.before);}
 need(reverse===c.complete_before,"entire correction reverse "+role);
 let second=reverse;for(const e of c.edits)second=second.replace(e.before,e.after);need(second===R[target],"entire second forward "+role);
 const originalFailure=c.complete_original_failure||c.complete_original_SOURCE_failure;
 need(originalFailure&&typeof originalFailure.message==="string"&&typeof originalFailure.stack==="string"&&typeof originalFailure.complete_source==="string","complete original SOURCE failure retained "+role);
 correctionRows.push({role,complete_record:pin(pins[role]),before:{blob_sha:git(c.complete_before),...U.identity(c.complete_before)},after:pin(pins[target]),complete_edits:c.edits,complete_original_error:originalFailure});
}
need(ready.status==="FAIL_PRESERVED_WITH108_PARTS_AND70_WHOLE_FILES_UNKNOWN_RECEIPT_UNRESOLVED"&&ready.actual_invocations===1&&ready.complete_terminal_absent===true,"original failed actual is not converted to successful original execution");
need(fail.status==="FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED"&&fail.window===13&&fail.unknown_create_outcomes_require_read_only_probe&&fail.no_decoder_or_mutation_retried,"whole original failure flags remain");
const retFailure={...returned.complete_result};delete retFailure.complete_failure;
need(eq(retFailure,fail)&&eq(pin(returned.complete_result.complete_failure),pin(P.fixed.original_failure)),"entire original return to failure equality");
need(env.schema==="heptatorch.main3908.dptr-inline.lossless-capture-envelope.v1"&&eq(env.binary_fields,[])&&eq(env.scalar_fields,[])&&env.unsafe_integer_lexemes_coerced_to_Number===false,"original complete lossless capture wrapper");
need(capture.actual_invocations===1&&capture.complete_tool_calls.length===640&&capture.complete_source_reads.length===22&&eq(capture.complete_return,returned)&&capture.no_automatic_retry,"all original invocation evidence retained");
need(eq(capture.old_W10_guard_before,capture.old_W10_guard_after),"entire older W10 guard remains unchanged");
const oldGuard=capture.complete_owned_states.filter(x=>x.key==="FIXED1071_ACTUAL_WINDOW:13");
need(oldGuard.length===1&&oldGuard[0].complete_value.status==="FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED"&&eq(pin(oldGuard[0].complete_value.complete_failure),pin(P.fixed.original_failure)),"original W13 guard stays failed");
const Capture=new Function(R["program/capture"]+";return createDptrMetadataCaptureCodec;")()(U,parseJSON);
const unknown=capture.complete_tool_calls[637],forbidden=P.forbidden_original_unknown_receipt;
need(unknown.ordinal===637&&unknown.tool==="mcp__codex_apps__github_create_blob"&&unknown.status==="TOOL_ERROR"&&unknown.complete_original_response.isError&&unknown.complete_original_response.structuredContent.error_code==="UNKNOWN","original CREATE637 unknown response retained");
need(eq(U.identity(unknown.complete_original_request.content),ident(forbidden))&&git(unknown.complete_original_request.content)===forbidden.blob_sha,"original wanted raw bytes reconstructed from saved capture only");
need(eq(U.identity(Capture.render(Capture.pack(unknown.complete_original_request))),unknown.complete_request_identity)&&eq(U.identity(Capture.render(Capture.pack(unknown.complete_original_response))),unknown.complete_original_response_identity),"original exact lossless request and response identities");
need(capture.complete_tool_calls.filter(x=>x.tool==="mcp__codex_apps__github_create_blob"&&x.complete_request_descriptor?.complete_content?.blob_sha===forbidden.blob_sha).length===1,"only one historical unknown CREATE");
need(probe.original_unknown_create_call===637&&probe.original_create_retried===false&&probe.original_window_restarted===false&&eq(probe.original_create_response,unknown.complete_original_response)&&probe.complete_response.structuredContent.error_code==="NOT_FOUND"&&String(probe.complete_response.structuredContent.error_data.status)==="404","complete historical readonly404 retained; no resolution inferred");
need(eq(probeEnv.scalar_fields,[{path:["complete_original_throw"],kind:"undefined"}])&&probeEnv.unsafe_integer_lexemes_coerced_to_Number===false,"original undefined probe throw remains typed");
const body=oldInput.window_input;
need(eq(pin(body.execution_start),pin(P.fixed.old_start))&&eq(pin(start.complete_Root_GO),pin(P.fixed.old_GO))&&eq(body.complete_official_pins,fail.complete_official_originals),"whole old input/START/GO/official chain");
need(eq(go.complete_current_selected_job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,16,17])&&go.complete_current_selected_job.steps.every(s=>s.status==="completed")&&eq(go.complete_current_selected_job.steps.filter(s=>s.conclusion==="skipped").map(s=>s.number),[7])&&go.complete_current_selected_job.id===155998395309&&go.complete_current_selected_job.status==="completed"&&go.complete_current_selected_job.conclusion==="success","original producer job10 steps distinct from failed host reception");
need(eq(wr.complete_official_input_identities,Object.fromEntries(Object.entries(body.complete_official_pins).map(([k,v])=>[k,ident(v)]))),"all four original official identities retained");
need(eq(pin(planMap.complete_originals.plan),pin(P.fixed.plan))&&Object.keys(planMap.complete_originals).length===8,"all eight original Plan inputs retained for future original admission");
const pw=plan.complete_windows[13],finish=pw.file_ordinals.filter(o=>plan.complete_files[o].complete_parts.at(-1).window===13),oldFiles=fail.completed_whole_files,newOrdinals=finish.slice(oldFiles.length),partRows=wr.complete_parts,byPart=new Map(partRows.map(r=>[r.ordinal,r]));
need(eq(pw.complete_part_ordinals,range(1037,1144))&&eq(finish,range(843,933)),"independently derived original108 parts and91 completed-file boundary");
need(eq(oldFiles.map(r=>r.ordinal),range(843,912))&&eq(newOrdinals,range(913,933)),"70 old whole receipts and21 remaining files");
need(eq(Object.keys(body.prior_part_receipt_pins).map(Number),range(1032,1036)),"five unchanged previous-window index pins");
need(eq(fail.completed_part_indexes.map(r=>r.ordinal),pw.complete_part_ordinals)&&eq(partRows.map(r=>r.ordinal),pw.complete_part_ordinals)&&wr.all_parts_persisted===true,"all108 saved indexes and original window rows complete");
const oldIndexRows=[];
for(let i=0;i<partRows.length;i++){
 const r=partRows[i],p=plan.complete_parts[r.ordinal],b=fail.completed_part_indexes[i];
 for(const k of ["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])need(eq(r[k],p[k]),"complete saved interval "+r.ordinal+"/"+k);
 need(p.end_exclusive-p.start===p.raw_identity.bytes&&p.raw_identity.bytes<=675000,"bounded original interval "+r.ordinal);
 need(eq(r.complete_canonical_base64_identity,ident(r.complete_canonical_base64_blob))&&r.complete_canonical_base64_blob.bytes===4*Math.ceil(p.raw_identity.bytes/3)&&r.complete_canonical_base64_blob.bytes<=900000&&r.complete_canonical_base64_blob.complete_remote_readback_verified===true,"original complete canonical storage identity "+r.ordinal);
 need(eq(r.complete_original_transport,{member:p.member,role:p.role,complete_identity:p.raw_identity,compressed_identity:p.compressed_identity,chunks:p.chunk_count,original_chunk_characters:16384,producer_chunk_text_hash_and_roundtrip_fields_present:true,complete_original_chunk_fields_verified:true,complete_base64_and_deflate_extent_verified:true,Adler32_verified:true,whole_compressed_and_raw_SHA256_verified:true}),"entire original twelve-field transport association "+r.ordinal);
 need(b.file_ordinal===p.file_ordinal&&b.part_index===p.part_index&&b.complete_index.complete_remote_readback_verified===true,"original saved index metadata binding "+r.ordinal);
 oldIndexRows.push({ordinal:r.ordinal,complete_index:b.complete_index,complete_saved_canonical_blob:r.complete_canonical_base64_blob,complete_raw_identity:r.raw_identity});
}
for(const b of oldFiles){const f=plan.complete_files[b.ordinal];need(b.path===f.path&&b.kind===f.kind&&eq(b.complete_original_identity,f.complete_identity)&&b.complete_receipt.complete_remote_readback_verified===true,"old whole receipt remains complete metadata binding "+b.ordinal);}
const needed=newOrdinals.flatMap(o=>plan.complete_files[o].complete_parts.map(p=>p.ordinal));
need(eq(needed,range(1120,1143))&&eq(newOrdinals.filter(o=>plan.complete_files[o].complete_identity.bytes===0),[919,923,926,929,932]),"exact24 saved raw intervals including all five empty files");
need(newOrdinals.reduce((n,o)=>n+plan.complete_files[o].complete_identity.bytes,0)===2294537,"complete remaining byte count2294537");
function expectedBase(f,parts){return{schema:"heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1",status:"PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY",ordinal:f.ordinal,kind:f.kind,path:f.path,complete_original_identity:f.complete_identity,original_mode:f.original_mode,original_physical:f.original_physical,case_priority:f.case_priority,complete_parts:parts,whole_file_SHA_and_EOF_verified:true,arbitrary_bytes_not_assumed_UTF8:true,all_unsafe_original_integer_lexemes_preserved_in_original_bytes:true,largest_original_part_bytes:675000,whole_file_buffer_allocated:false,original16MiB_global_predicate_passed:false,numerical_semantics_checked:false,native_or_application_qualified:false};}
const Context=new Function(R["new/context"]+";return createMain3908Window13SavedFinishContext;")()(U,parseJSON,eq,git,Capture),futureRows=[];
for(const o of newOrdinals){const f=plan.complete_files[o],rows=f.complete_parts.map(p=>byPart.get(p.ordinal));need(rows.every(Boolean),"every future whole interval already exists "+o);need(eq(Object.keys(f.original_physical).sort(),["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"]),"all seven original physical integers "+o);need(eq(Context.baseReceipt(f,rows),expectedBase(f,rows)),"entire original finalizer receipt field projection "+o);
 const raw=JSON.stringify(expectedBase(f,rows))+"\n";
 if(o===913)need(raw===unknown.complete_original_request.content&&git(raw)===forbidden.blob_sha,"independently reconstructed original913 wanted text is exact");
 futureRows.push({ordinal:o,path:f.path,complete_original_identity:f.complete_identity,original_mode:f.original_mode,original_physical:f.original_physical,complete_original_part_ordinals:rows.map(r=>r.ordinal),original_finalizer_logical_identity:{blob_sha:git(raw),...U.identity(raw)},SOURCE_projection_only:true,whole_bytes_received_by_peer:false});}
const outgoing=fail.completed_part_indexes.filter(r=>r.ordinal===1144);
need(outgoing.length===1&&outgoing[0].complete_index.blob_sha==="96f40542157b6a7b8816a93e459543d79343a9ee"&&eq(ident(outgoing[0].complete_index),ident(A.scope.outgoing_original_index)),"original outgoing1144 index unchanged");
const eof=wr.complete_original_delivery_EOF;
need(wr.complete_encoded_characters===eof.complete_encoded_characters_including_all_indices_and_proof&&wr.complete_encoded_characters<=4194304&&eof.complete_raw_bytes_including_index_and_proof<=67108864&&eof.complete_whole_file_reference_bytes_including_index_and_proof<=67108864&&eof.complete_files_including_index_and_proof<=256,"all original successful part-window budgets retained");
need(wr.original16MiB_global_predicate_passed===false&&wr.original_failure_reclassified===false&&wr.application_qualified===false&&plan.original16MiB_global_predicate_passed===false&&plan.original64MiB_global_selected_predicate_passed===false,"historical global refusals and application HOLD remain");
function clause(role,text,label){const r=R[role],at=r.indexOf(text);need(at>=0,label);return{role,label,byte_offset:U.identity(r.slice(0,at)).bytes,complete_text:text,complete_identity:U.identity(text)};}
function wholeCut(role,begin,end,label){const r=R[role],a=r.indexOf(begin),b=end?r.indexOf(end,a+begin.length):r.length;need(a>=0&&b>a,"complete source block "+label);const body=r.slice(a,b),row={role,label,complete_source:pin(pins[role]),byte_offset:U.identity(r.slice(0,a)).bytes,complete_body:body,...U.identity(body)};cuts.push(row);return body;}
const finalizer=wholeCut("original/window","async function finalizeFile(","return{receiveWindow,finalizeFile,base64};","unchanged original complete finalizer");
const join=wholeCut("original/collection_join","async function join(","return{join};","unchanged original complete CollectionJoin");
wholeCut("new/context","function decorate(","function admit(","whole new append-only provenance function");
wholeCut("new/executor","async function run(input,options){","return Object.freeze({run,bare,goValue,startValue,requirements,snapshot});","whole new execution and failure branches");
wholeCut("program/durable_io","async function publish(","async function claim(","unchanged publication/UNKNOWN state machine");
wholeCut("new/loader","async function prepareMain3908Window13SavedFinish(",null,"whole new loader and state isolation");
const clauses=[];
const table=[
["original/window","if(receipts.length!==f.complete_parts.length)throw Error(\"every original file part required before whole completion\");","unchanged all-parts gate"],
["original/window","r.ordinal!==e.ordinal||r.file_ordinal!==ordinal||r.part_index!==i||r.start!==offset||r.end_exclusive!==e.end_exclusive||!eq(r.raw_identity,e.raw_identity)","unchanged exact ordered intervals"],
["original/window","const bytes=codec.decodeBase64(raw);if(base64(bytes)!==raw||!eq(U.identity(bytes),e.raw_identity))","unchanged canonical decoding and raw identity"],
["original/window","hash.update(bytes);offset+=bytes.length;used.push(r);","unchanged streaming whole-file hash"],
["original/window","if(offset!==f.complete_identity.bytes||!eq(actual,f.complete_identity))throw Error(\"complete original file SHA and EOF\");","unchanged whole hash and EOF"],
["original/collection_join","windowPins.length===16","all sixteen independent window terminals still required"],
["original/collection_join","eq(t.complete_finished_files.map(r=>r.ordinal),expectedFinished)&&t.finished_whole_file_count===expectedFinished.length","original exact completion boundary"],
["original/collection_join","eq(r.original_physical,expected.original_physical)","original full physical values compared"],
["original/collection_join","eq(r.complete_parts,expected.complete_parts.map(p=>parts.get(p.ordinal)))","original complete intervals compared"],
["original/collection_join","r.original16MiB_global_predicate_passed===false&&r.numerical_semantics_checked===false&&r.native_or_application_qualified===false","original receipt qualification boundary"],
["original/collection_join","parts.size===1333&&fileRows.size===1086","original whole collection populations"],
["new/context","const out=raw.slice(0,-2)+',\"complete_independent_continuation\":'+JSON.stringify(provenance)+\"}\\n\";","append-only continuation provenance"],
["new/context","delete parsed.complete_independent_continuation;need(eq(parsed,expectedBase)","all original receipt fields retained"],
["new/loader","p.blob_sha!==\"dfd10595330f1660877b1cea2be961b7fd1d65c3\"&&p.blob_sha!==\"c9524ed3a622ea546ef6f0f1388fa8bdac17e171\"","loader cannot directly read original log or unknown receipt"],
["new/loader","bounded_publication,codec,collection_join,executor,identity,json,original_publisher,plan_admission,streamsha,strict12,utf8,window","all twelve original dependency names"],
["new/loader","key.startsWith(input.namespace+\":\")","old state namespace inaccessible"],
["new/loader","owned.set(key,row);","complete local value retained before external state"],
["new/loader","row.complete_value_envelope=encoded;delete row.complete_value;","lossless local capture before external state"],
["new/loader","io.state.set(key,Capture.unpack(encoded))","independent external state value"],
["new/loader","codec=Object.freeze({decodeBase64:allCodec.decodeBase64})","only raw saved base64 decoding exposed"],
["new/loader","records(){throw Error(\"W13 saved finish prohibits any original stream/log reception\");}","old stream/log receiver unavailable"],
["new/loader","decodeChunks(){throw Error(\"W13 saved finish prohibits all compressed stream decoding\");}","compressed decoding unavailable"],
["new/executor","if(!options||options.execute_actual_saved_finish!==true)return pending;","pending returns before any actual action"],
["new/executor","options.authorization===authorization&&!invoked","explicit new once guard"],
["new/executor","input.complete_GO.blob_sha!==profile.fixed.old_GO.blob_sha&&input.execution_start.blob_sha!==profile.fixed.old_start.blob_sha","new GO and START cannot equal old identities"],
["new/executor","eq(go,goValue(input,go.source_publication))","every new GO field compared"],
["new/executor","eq(start,startValue(input))","every new START field compared"],
["new/executor","need(await IO.claim(guard)===null","new independent claim required"],
["new/executor","C.Plan.admit({complete_raw:originalRaw,complete_identities:originalIds})","original Plan admission retained for future actual"],
["new/executor","eq(d.plan,context.plan)&&eq(d.pins.plan,id(profile.fixed.plan))","whole actual original Plan unchanged"],
["new/executor","Context.index(record,p,d.pins.plan,context.original_start,expected)","all saved indexes checked against original rows"],
["new/executor","Context.whole(record,f,rows);","old70 complete receipt fields retained"],
["new/executor","const complete=await Window.finalizeFile(token,ordinal,rows,{","original finalizer called directly"],
["new/executor","context.required_raw_part_ordinals.includes(expected.ordinal)","only next permitted saved raw part"],
["new/executor","rawReads.push(record);readPosition++;","raw read intent captured before dispatch"],
["new/executor","readPosition===rows.length&&published===null","publish only after all intervals once"],
["new/executor","if(ordinal===913)need(raw===context.original_unknown_wanted_raw&&eq(basePin,profile.forbidden_original_unknown_receipt)","old wanted913 whole text is compared, not published"],
["new/executor","published=await publishRaw(\"new-whole-files/\"+String(ordinal).padStart(4,\"0\"),decoratedRaw);","only new explicitly decorated receipt is published"],
["new/executor","expected.blob_sha!==profile.forbidden_original_unknown_receipt.blob_sha&&expected.bytes<=16777216","oldc952 publication blocked at full byte identity"],
["new/executor","retain(\"pending/\"+label,{complete_raw:raw,complete_expected:expected});","full publication bytes captured before IO"],
["new/executor","complete_start:input.execution_start","new terminal uses new START"],
["new/executor","complete_window_result:context.complete_window_result,complete_part_indexes:context.original_part_indexes","whole original result and108 indexes reused"],
["new/executor","old_execution_still_failed:true,original_unknown_CREATE_still_not_retried:true","new completion does not reclassify old failure"],
["new/executor","rawPrimaryThrow=error;primaryThrown=true;","primary throw tracked including null and undefined"],
["new/executor","retained.set(\"original-primary-throw-before-capture\"","raw primary saved before fallible external capture"],
["new/executor","complete_secondary_capture_failures:captureFailures.slice()","secondary failures retained separately"],
["program/durable_io","old?.phase===\"CREATE_DISPATCHED\"||old?.phase===\"UNKNOWN_CREATE_OUTCOME\"","original unknown mutation quarantine retained"],
["program/durable_io","unknown create retained; execution stopped after one read-only probe","unknown CREATE stops even after readonly probe"],
["program/durable_io","if(old!==undefined&&old!==null)return old;","null/undefined unclaimed guard handling retained"],
["program/durable_io","name.startsWith(\"main3908-global1071:\")","new claim matches unchanged IO accepted prefix"]
];
for(const row of table)clauses.push(clause(...row));
need(!R["new/executor"].includes(".receiveWindow(")&&!R["new/executor"].includes("decodeChunks(")&&!R["new/executor"].includes("fetch_workflow_job_logs"),"new executor has no old stream/decoder/log execution route");
const order=["const go=await readMetadata","const start=await readMetadata","need(await IO.claim","stage=\"ADMIT_UNCHANGED_ORIGINAL_PLAN\"","stage=\"VERIFY108_SAVED_INDEXES_AND5_ORIGINAL_PRIORS\"","stage=\"VERIFY70_COMPLETE_EXISTING_WHOLE_RECEIPTS\"","stage=\"FINALIZE_ONLY21_FROM24_SAVED_RAW_PARTS\"","stage=\"CAPTURE_AND_PERSIST_NEW_IO_AND_BYTE_ONLY_TERMINAL\""];
const offsets=order.map(s=>R["new/executor"].indexOf(s));
need(offsets.every((p,i)=>p>=0&&(i===0||p>offsets[i-1])),"authorization, original Plan, all metadata, raw finalization and terminal order");
const ac=json("author/controls_result");
need(ac.status==="PASS_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS_ONLY"&&ac.checks===62&&ac.complete_checks.length===62&&ac.case_count===16&&ac.complete_cases.length===16,"complete author16-case/62-assertion evidence bound, not rerun");
need(ac.original_actual_payloads_read===0&&ac.original_compressed_stream_decodes===0&&ac.actual_GO_or_START_created===false&&ac.real_Git_calls===0&&ac.native_or_Torch_executed===false,"complete author controls explicitly nonnative");
const expectedNames=["empty","binary-no-UTF8","two-intervals","missing-interval","wrong-offset","wrong-part-hash","wrong-whole-hash","truncated-canonical","append-only-new-provenance","wrong-GO","wrong-START","old-START","existing-guard","throw-null","throw-undefined","capture-null"];
need(eq(ac.complete_cases.map(c=>c.name),expectedNames),"all original control names and order retained");
for(const c of ac.complete_cases)need(c.explicit_NON_NATIVE===true&&c.real_Git_calls===0,"explicit nonnative saved evidence "+c.name);
for(const name of expectedNames.slice(3,8)){const c=ac.complete_cases.find(x=>x.name===name);need(c.complete_return===null&&c.publication_count===0&&typeof c.complete_error.message==="string","saved finalizer refusal has zero publication "+name);}
for(const name of expectedNames.slice(9)){const c=ac.complete_cases.find(x=>x.name===name);need(c.Plan_admit_calls===0&&c.actual_START_created===false&&c.complete_return.status==="STOP_NEW_SAVED_FINISH_NO_AUTOMATIC_RETRY"&&c.complete_return.additional_failure_Git_IO_attempted===false,"saved early stop before Plan/publication "+name);}
for(const name of ["throw-null","throw-undefined"]){const c=ac.complete_cases.find(x=>x.name===name);need(c.complete_return.complete_original_error.type===name.slice(6)&&c.complete_snapshot.complete_primary_throw.type===name.slice(6),"saved primitive primary preserved "+name);}
need(ac.complete_cases.find(c=>c.name==="capture-null").complete_return.complete_secondary_capture_failures.length>=2,"saved external-capture failure preserves primary and secondary");
const sourceReplacements=json("author/replacement");
need(sourceReplacements.status==="INTERRUPTED_SOURCE_REVIEW_OUTCOME_UNKNOWN_NO_ACTUAL_OR_MUTATION"&&sourceReplacements.prior_invocation_git_mutations===0&&sourceReplacements.prior_actual_capabilities_denied===true,"author interrupted SOURCE outcome remains UNKNOWN");
need(I.complete_preserved_peer_interruption.outcome==="UNKNOWN_NO_FROZEN_PURE_RESULT"&&I.complete_preserved_peer_interruption.external_mutations===0&&I.complete_preserved_peer_interruption.actual_START===0,"peer interrupted SOURCE outcome remains UNKNOWN");
const observation=json("peer/pending");
need(observation.scope==="SOURCE_PENDING_ONLY_NO_NEW_GO_OR_START"&&observation.observed_pending_equals_requirements===true&&eq(observation.complete_loader_pin,pin(pins["new/loader"]))&&eq(observation.complete_input_pin,pin(pins["new/input"])),"independent complete pending observation bindings");
need(typeof captureFresh==="function","complete fresh capture callback required before comparison");
const bySHA=new Map(sourceRows.map(r=>[r.blob_sha,R[r.role]])),calls={source_reads:[],actual_tools:[],state_get:[],state_set:[]};
const noTool=name=>async(...args)=>{calls.actual_tools.push({name,args});throw Error("SOURCE peer actual tool forbidden");};
const io={readSource:async p=>{need(bySHA.has(p.blob_sha)&&!I.forbidden_direct_reads.includes(p.blob_sha),"pending full source allowlist "+p.blob_sha);calls.source_reads.push({pin:p});return bySHA.get(p.blob_sha);},tools:{mcp__codex_apps__github_fetch_blob:noTool("fetch"),mcp__codex_apps__github_create_blob:noTool("create")},state:{get(k){calls.state_get.push(k);throw Error("SOURCE peer state read forbidden");},set(k,v){calls.state_set.push({key:k,value:v});throw Error("SOURCE peer state write forbidden");}}};
const prepare=new Function("return ("+R["new/loader"]+");")(),prepared=await prepare(input,io),requirements=prepared.requirements(input),pending=await prepared.run(input);
const fresh={schema:"heptatorch.main3908.window13.independent-peer-pending-observation.v1",scope:"SOURCE_PENDING_ONLY_NO_NEW_GO_OR_START",complete_loader_pin:pin(pins["new/loader"]),complete_input_pin:pin(pins["new/input"]),complete_source_context:prepared.complete_source_context,complete_requirements:requirements,complete_pending_return:pending,complete_source_reads:prepared.complete_source_reads,complete_observed_calls:calls,observed_pending_equals_requirements:eq(pending,requirements),complete_pending_snapshot:prepared.snapshot()};
const freshRaw=JSON.stringify(fresh,null,2)+"\n";await captureFresh("complete-pending-observation",freshRaw);
need(freshRaw===R["peer/pending"],"whole fresh pending output exactly equals saved independent40829-byte observation");
need(calls.source_reads.length===30&&calls.actual_tools.length===0&&calls.state_get.length===0&&calls.state_set.length===0,"pending replay used30 source reads and no live tool/state");
need(prepared.complete_source_context.checks===228&&prepared.actual_plan_admit_calls_during_preparation===0&&prepared.actual_payload_reads_during_preparation===0&&prepared.original_stream_calls_during_preparation===0&&prepared.actual_START_created===false,"original Plan.admit/raw decode/START absent during pending");
need(fresh.complete_pending_snapshot.invoked===false&&fresh.complete_pending_snapshot.complete_terminal===null&&fresh.complete_pending_snapshot.complete_metadata_reads.length===0&&fresh.complete_pending_snapshot.complete_saved_raw_reads.length===0&&fresh.complete_pending_snapshot.complete_new_finished_files.length===0,"pending snapshot preserves no-actual boundary");
return{schema:"heptatorch.main3908.window13.saved-finish-independent-SOURCE-peer.v1",status:"PASS_LIMITED_SOURCE_AND_SAVED_METADATA_ACTUAL_HOLD",independence:I.independence,complete_author_Ready:pin(pins.author_ready),complete_author_roster:pin(pins.author_roster),complete_production:A.complete_production,checks:checks.length,complete_checks:checks,complete_input_roster:sourceRows,complete_correction_evidence:correctionRows,complete_original_unknown_CREATE:unknown,complete_original_probe:probeEnv,complete_original_failed_guard:oldGuard[0],complete_original_W10_guard:capture.old_W10_guard_after,complete_old_metadata_bindings:{original_official_pins:body.complete_official_pins,original_START:body.execution_start,original_window_result:fail.complete_window_result,complete108_saved_indexes:fail.completed_part_indexes,complete5_prior_indexes:body.prior_part_receipt_pins,complete70_whole_file_receipts:oldFiles},complete_saved_part_metadata:oldIndexRows,complete_remaining_file_metadata:futureRows,complete_outgoing_original_index:outgoing[0],complete_source_clause_evidence:clauses,complete_original_and_new_function_bodies:cuts,complete_execution_order:order.map((s,i)=>({source:s,character_offset:offsets[i]})),complete_pending_observation:pin(pins["peer/pending"]),fresh_pending_complete_identity:U.identity(freshRaw),pending_context_checks:228,complete_author_controls_preserved:{source:pin(pins["author/controls"]),result:pin(pins["author/controls_result"]),case_names:expectedNames,cases:16,assertions:62,reexecuted_by_peer:false},complete_author_interruption:sourceReplacements,complete_peer_interruption:I.complete_preserved_peer_interruption,findings:[],production_modified:false,scope:{original_failure_still_FAILED:true,original_CREATE637_still_UNKNOWN:true,old_c952_direct_reads:0,old_c952_CREATE_calls:0,whole_old_payload_rehashes:0,actual_saved_raw_part_reads:0,actual_stream_decodes:0,old_receiver_or_executor_calls:0,actual_GO_or_START_created:false,original_Plan_admit_calls:0,original_CollectionJoin_calls:0,native_or_Torch_executed:false,refs_written:false,new_completion_qualified:false,full_collection_qualified:false,numerical_qualified:false},limits:P.unchanged_limits};
}
