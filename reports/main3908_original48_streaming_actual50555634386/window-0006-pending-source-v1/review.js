function reviewFixed1071Window6SourceBoundaries(input,U,gitBlobSha){
"use strict";
const checks=[],need=(v,label)=>{if(!v)throw Error("W6 source review: "+label);checks.push(label);};
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),range=(n,c)=>Array.from({length:c},(_,i)=>n+i),bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const bind=(raw,p,label)=>{need(typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&gitBlobSha(raw)===p.blob_sha,"complete source "+label);return raw;};
need(input.schema==="heptatorch.main3908.fixed1071.window6-source-boundary-review-input.v1","review input schema");
const d=input.complete_derivation,g=input.complete_generation_input,r=input.complete_pending_result,projection=r.complete_plan_projection;
need(d.status==="PASS_SOURCE_DERIVATION_ONLY_ACTUAL_HOLD"&&d.complete_before_after_inverses_verified===true,"derivation source-only result");
need(r.status==="PASS_SOURCE_METADATA_PREPARATION_ACTUAL_WINDOW6_HOLD","original pending mode outcome");
need(r.complete_original_pending_output.operation==="pending-no-window-read"&&r.complete_original_pending_output.complete_result.status==="HOLD_EXPLICIT_ACTUAL_WINDOW_EXECUTION_REQUIRED","no active original loader branch");
need(r.complete_original_pending_output.complete_plan_admission.checks===18443&&r.complete_checks.length===68,"original plan admission and current preparation checks");
const profile=JSON.parse(bind(input.complete_profile_raw,input.complete_profile,"unchanged profile"));
const loader=bind(input.complete_loader_raw,input.complete_loader,"unchanged loader");
const executor=bind(input.complete_executor_raw,profile.complete_sources.executor,"unchanged executor");
const window=bind(input.complete_window_raw,profile.complete_sources.window,"unchanged window");
need(Object.keys(profile.complete_sources).length===12&&equal(r.complete_original_pending_output.complete_source_identities,profile.complete_sources),"all twelve original production source pins unchanged");
need(equal(profile.limits,{raw_part_bytes:675000,canonical_base64_characters:900000,complete_chunk_characters:16384,maximum_stream_bytes:1048576,maximum_encoded_characters_per_window:4194304,maximum_window_original_file_references_bytes:67108864,maximum_window_files_including_metadata:256,maximum_log_bytes:16777216,whole_file_aggregate_allocated:false,all_originals_aggregate_allocated:false}),"complete original limits and streaming boundaries");
const prepar=JSON.parse(d.complete_preparation_input_raw),host=JSON.parse(d.complete_host_input_raw),future=JSON.parse(d.complete_future_template_raw),boundary=JSON.parse(d.complete_boundary_raw);
for(const item of [[d.complete_program,d.complete_program_identity,"generated pending program"],[d.complete_preparation_input_raw,d.complete_preparation_input_identity,"generated pending input"],[d.complete_host_input_raw,d.complete_host_input_identity,"generated pending host"],[d.complete_future_template_raw,d.complete_future_template_identity,"future incomplete template"],[d.complete_boundary_raw,d.complete_boundary_identity,"explicit boundary"]])bind(item[0],item[1],item[2]);
need(host.window_input.window===6&&future.window_input.window===6,"only fixed window6");
for(const [label,h]of [["pending",host],["future",future]]){
 need(equal(Object.keys(h.window_input.complete_official_pins).sort(),["artifacts","jobs","log","run"])&&Object.values(h.window_input.complete_official_pins).every(x=>x===null),"all four official originals remain absent "+label);
 need(!Object.hasOwn(h.window_input,"execution_start"),"no execution START "+label);
 need(equal(h.complete_profile,input.complete_profile)&&equal(h.window_input.complete_host_profile,input.complete_profile),"same frozen profile "+label);
}
need(equal(Object.keys(host.window_input.prior_part_receipt_pins),[]),"pending source invokes no prior payload");
need(equal(Object.keys(future.window_input.prior_part_receipt_pins).map(Number),range(882,11)),"future exact eleven prior metadata pins");
need(boundary.status==="HOLD_W6_OFFICIAL_ORIGINALS_ROOT_GO_AND_ACTUAL_EXECUTION"&&boundary.previous_actual_publication==="33b2da31c4a9cf633de90f5de27640a1c040bc4f","actual previous publication and explicit new HOLD");
need(boundary.original_job===155998393410&&boundary.original_job_metadata_received===false&&boundary.official_log_first_read_owned_by==="Root","official job identity is expected, not received");
need(Object.values(boundary.complete_official_pins).every(x=>x===null),"no fabricated official locator");
const w=projection.complete_window_plan,c=projection.complete_window_collection,files=projection.complete_referenced_files;
need(w.window===6&&c.window===6&&equal(w.complete_part_ordinals,range(893,36)),"exact thirty-six planned parts893..928");
need(equal(w.file_ordinals,range(818,10))&&equal(files.map(f=>f.ordinal),range(818,10)),"ten full referenced file metadata records");
need(w.complete_chunk_count===207&&w.data_encoded_characters===3049620,"exact prepared data chunk and encoded census");
need(equal(w.complete_data_log,{bytes:3191023,sha256:"a31fa4dbed79e98447e801e209b8641fd923a6a7671a2dffaa48ba120c22f121"}),"complete prepared data log identity is distinct from missing Actions log");
need(equal(c.complete_log,{bytes:3200073,sha256:"7a792a32442c0e947182731039fa1c4467cea11ac6e23d3d90990989a43299c3"}),"complete prepared index-plus-data log identity");
need(equal(c.complete_index,{bytes:27348,sha256:"6bfdb86c329603116357db577ce24f6962de14c033fdcaf1c9324e7e04ab0de6"}),"complete prepared index identity");
const finishing=files.filter(f=>Math.max(...f.complete_parts.map(p=>p.window))===6);
const deferred=files.filter(f=>Math.max(...f.complete_parts.map(p=>p.window))>6);
const prior=finishing.flatMap(f=>f.complete_parts.filter(p=>p.window<6));
const current=files.flatMap(f=>f.complete_parts.filter(p=>p.window===6));
const outgoing=deferred.flatMap(f=>f.complete_parts.filter(p=>p.window===6));
need(equal(finishing.map(f=>f.ordinal),range(818,9))&&equal(projection.complete_finishing_file_ordinals,range(818,9)),"nine finishing whole files818..826");
need(equal(deferred.map(f=>f.ordinal),[827])&&equal(projection.complete_deferred_file_ordinals,[827]),"827 remains deferred");
need(equal(prior.map(p=>p.ordinal),range(882,11))&&equal(projection.complete_required_prior_part_ordinals,range(882,11)),"exact inherited intervals882..892");
need(equal(current.map(p=>p.ordinal),range(893,36))&&equal(outgoing.map(p=>p.ordinal),range(910,19)),"all new intervals and nineteen future outgoing intervals");
need(current.reduce((n,p)=>n+p.raw_identity.bytes,0)===18803767&&w.raw_part_bytes===18803767,"all planned raw bytes18803767");
need(files.reduce((n,f)=>n+f.complete_identity.bytes,0)===30344335&&w.complete_file_bytes_referenced===30344335,"all referenced whole byte sizes30344335");
need(current.reduce((n,p)=>n+p.encoded_characters,0)===3049620&&current.reduce((n,p)=>n+p.chunk_count,0)===207,"independent per-part encoded and chunk sum");
need(c.complete_EOF.complete_encoded_characters===3057356&&c.complete_EOF.index_encoded_characters===7736&&c.complete_EOF.complete_chunk_count===208,"original prepared index and data complete EOF");
need(w.data_encoded_characters<=3145728&&c.complete_EOF.index_encoded_characters<=524288&&w.data_encoded_characters+c.complete_EOF.index_encoded_characters+524288<=4194304,"unchanged actual proof/index/data encoded bounds reserve");
need(w.raw_part_bytes+2*675000<=67108864&&w.complete_file_bytes_referenced+2*675000<=67108864&&files.length+2<=256,"original raw/reference/population windows keep all metadata budgets");
need(c.complete_EOF.actual_native_or_application_qualification===false&&c.complete_EOF.original_failure_reclassified===false,"original prepared EOF scope");
for(const f of files){
 let offset=0;
 need(f.kind==="original"&&f.case_priority===false,"exact non-priority original "+f.ordinal);
 for(let i=0;i<f.complete_parts.length;i++){
  const p=f.complete_parts[i];
  need(p.file_ordinal===f.ordinal&&p.part_index===i&&p.start===offset&&p.end_exclusive-p.start===p.raw_identity.bytes,"all original interval coordinates "+p.ordinal);
  need(p.raw_identity.bytes>=0&&p.raw_identity.bytes<=675000&&p.compressed_identity.bytes<=1048576&&p.encoded_characters%4===0&&p.chunk_count>=1,"all original part caps including empty interval "+p.ordinal);
  offset=p.end_exclusive;
 }
 need(offset===f.complete_identity.bytes,"planned exact whole extent "+f.ordinal);
}
const large=deferred[0];
need(large.complete_identity.bytes===16940568&&large.complete_identity.sha256==="6e011429ef9327eec0cd7860d8e113675f0656eef76b237e2f80055da82ae41b","complete original large-file identity");
need(large.path==="applications/step16x2/historical-reference/f64step16/restored/complete-originals.json"&&large.old16MiB_original_predicate_passed===false&&large.complete_identity.bytes>16777216,"original file827 strict16MiB refusal preserved");
need(equal(large.complete_parts.map(p=>p.ordinal),range(910,26))&&large.complete_parts.filter(p=>p.window===7).length===7,"file827 requires all26 intervals through935, not only W6 nineteen");
need(finishing.every(f=>f.old16MiB_original_predicate_passed===true),"finishing files retain their original old16MiB classification");
const previousReady=JSON.parse(g.complete_previous_ready_raw),terminal=JSON.parse(g.complete_previous_terminal_raw);
for(const row of g.complete_incoming_indexes){
 const record=JSON.parse(row.complete_raw),p=prior.find(p=>p.ordinal===row.ordinal),r=record.complete_part;
 need(equal(record.complete_start,bare(terminal.complete_start)),"incoming actual W5 START "+row.ordinal);
 need(equal(record.complete_data_plan,{bytes:projection.complete_plan_identity.bytes,sha256:projection.complete_plan_identity.sha256}),"incoming full original plan "+row.ordinal);
 for(const key of ["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])need(equal(r[key],p[key]),"incoming exact original "+row.ordinal+" "+key);
 need(equal(r.complete_original_transport.complete_identity,p.raw_identity)&&equal(r.complete_original_transport.compressed_identity,p.compressed_identity)&&r.complete_original_transport.chunks===p.chunk_count,"incoming original compressed and raw protocol "+row.ordinal);
 need(r.complete_canonical_base64_identity.bytes===4*Math.ceil(p.raw_identity.bytes/3)&&equal({bytes:r.complete_canonical_base64_blob.bytes,sha256:r.complete_canonical_base64_blob.sha256},r.complete_canonical_base64_identity),"incoming full canonical storage metadata "+row.ordinal);
 need(equal(future.window_input.prior_part_receipt_pins[String(row.ordinal)],row.pin),"future input pin "+row.ordinal);
}
const out=r.complete_original_pending_output.complete_result,ledger=r.complete_read_ledger;
need(equal(out.expected_finishing_file_ordinals,range(818,9))&&equal(out.required_prior_part_ordinals,range(882,11))&&out.expected_original_part_count===36,"unchanged executor independently derives exact new populations");
need(ledger.complete_reads.length===23&&ledger.complete_reads.every(x=>x.status==="PASS_COMPLETE_BYTES"),"all23 complete source and metadata inputs");
for(const key of ["actual_state_loads","actual_state_stores","original_log_reads_during_pending","original_part_reads","original_stream_decodes","original_byte_publications"])need(ledger[key]===0,"pending zero "+key);
need(ledger.actual_START_created===false&&out.actual_START_created===false,"pending did not create actual START");
need(loader.includes("{execute_actual_window_bytes:false}")===false&&d.complete_program.includes("{execute_actual_window_bytes:false}"),"caller fixes original loader operation to pending");
const pendingAt=executor.indexOf('if(!options||options.execute_actual_window_bytes!==true)'),actualAt=executor.indexOf('need(input.execution_start&&input.execution_start.blob_sha');
need(pendingAt>=0&&actualAt>pendingAt&&executor.indexOf('const entries=Object.entries(input.complete_official_pins);')>actualAt,"original pending return precedes official original reads and START branch");
need(executor.includes('const guardPrefix=')===false&&executor.includes('guardPrefix="FIXED1071_ACTUAL_WINDOW:"'),"original shared once guard namespace unchanged");
need(executor.includes('Math.max(...d.plan.complete_files[o].complete_parts.map(p=>p.window))===n')&&executor.includes('filter(p=>p.window<n)')&&executor.includes('Window.finalizeFile(token,ordinal,rows'),"original cross-window finishing and full interval finalization retained");
const fn=window.slice(window.indexOf("async function finalizeFile("),window.indexOf("return{receiveWindow,finalizeFile,base64};"));
need(fn.includes("hash=streamSHA.create()")&&fn.includes("hash.update(bytes);offset+=bytes.length")&&fn.includes("hash.finish()"),"whole file verification retains original incremental SHA");
need(fn.includes("receipts.length!==f.complete_parts.length")&&fn.includes("r.start!==offset")&&fn.includes("offset!==f.complete_identity.bytes"),"original full part population, contiguous offsets and EOF");
need(fn.includes("raw.length>900000")&&fn.includes("base64(bytes)!==raw")&&fn.includes("!eq(U.identity(bytes),e.raw_identity)"),"original canonical base64 and every full raw interval binding");
need(!fn.includes("new Uint8Array(f.complete_identity.bytes)")&&!fn.includes("Buffer.concat")&&!fn.includes("bytes.join")&&fn.includes("whole_file_buffer_allocated:false"),"unchanged finalizer does not allocate a large whole-file buffer");
need(window.includes("155998393410")&&window.includes('original16MiB_global_predicate_passed:false'),"fixed actual W6 job and original global refusal remain in receiver");
need(d.complete_source_edits.length===17&&d.complete_host_edits.length===5&&d.complete_input_edits.length===3,"complete narrow W5 to W6 edit population");
let restored=d.complete_program;
for(const e of d.complete_source_edits.slice().reverse()){need(restored.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"inverse exact current "+e.label);restored=restored.slice(0,e.character_offset)+e.before+restored.slice(e.character_offset+e.after.length);}
need(restored===g.complete_parent_program_raw,"entire parent pending program recovered");
return{
 schema:"heptatorch.main3908.fixed1071.window6-source-boundary-review.v1",
 status:"PASS_SOURCE_METADATA_AND_PRIOR_INDEX_BINDINGS_ONLY_W6_ACTUAL_HOLD",
 checks:checks.length,complete_checks:checks,plan_admission_checks:18443,preparation_checks:68,derivation_checks:d.complete_checks.length,
 original_production_sources:12,production_source_edits:0,
 pending_original_metadata_reads:23,previous_actual_metadata_index_reads:11,
 actual_official_inputs_received:false,actual_original_log_reads:0,actual_original_payload_reads:0,actual_stream_decodes:0,actual_START_created:false,
 previous_publication:g.previous_actual_publication,new_parts:range(893,36),finishing_files:range(818,9),incoming_parts:range(882,11),outgoing_parts:range(910,19),deferred_file:827,
 original_large_file_refusal_preserved:true,whole_file_aggregate_allocated:false,
 full_application_qualified:false,native_or_Torch_executed:false,refs_written:false
};
}
