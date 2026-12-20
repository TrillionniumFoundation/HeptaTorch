async function verifyFixed1071WindowMetadata(packet,deps) {
  const checks=[],reads=[],j=x=>JSON.stringify(x),canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  const same=(a,b)=>j(canonical(a))===j(canonical(b)),need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);},id=p=>({bytes:p.bytes,sha256:p.sha256}),pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function whole(p,lossless=false){const raw=await deps.readRaw(p.blob_sha),a=deps.identity(raw);need(typeof raw==="string"&&a.bytes===p.bytes&&a.sha256===p.sha256&&deps.gitBlob(raw)===p.blob_sha,"whole "+p.blob_sha);reads.push(pin(p));return lossless?deps.parseLossless(raw).value:JSON.parse(raw);}
  need(packet.schema==="heptatorch.main3908.fixed1071.metadata-publication-input.v1","input schema");
  const plan=await whole(packet.complete_plan,true),t=await whole(packet.complete_terminal),w=await whole(t.complete_window_result),io=await whole(t.complete_payload_IO),outer=await whole(packet.complete_outer);
  const n=packet.window,pw=plan.complete_windows[n],byPart=new Map(plan.complete_parts.map(x=>[x.ordinal,x])),byFile=new Map(plan.complete_files.map(x=>[x.ordinal,x]));
  need(n===t.window&&n===w.window&&n===io.window,"one window");
  need(t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY","actual byte statuses");
  const outerTerminal={...outer.complete_result};delete outerTerminal.complete_terminal;
  need(same(outerTerminal,t)&&same(pin(outer.complete_result.complete_terminal),pin(packet.complete_terminal)),"outer complete terminal binding");
  need(same(t.complete_data_plan,id(packet.complete_plan))&&same(w.complete_original_delivery_EOF.complete_data_plan,id(packet.complete_plan)),"whole data plan binding");
  need(same(t.complete_official_originals,packet.complete_official_originals),"all four official original pins");
  need(same(t.complete_start,packet.complete_start),"single actual START");
  need(t.original_part_count===pw.complete_part_ordinals.length&&same(w.complete_parts.map(x=>x.ordinal),pw.complete_part_ordinals)&&same(t.complete_part_indexes.map(x=>x.ordinal),pw.complete_part_ordinals),"all planned parts in exact order");
  const prior=new Map();
  for(const p of packet.complete_prior_part_indexes){const b=await whole(p.complete_index);need(b.complete_part.ordinal===p.ordinal,"prior index ordinal "+p.ordinal);prior.set(p.ordinal,b.complete_part);}
  const indexes=new Map(prior);
  for(let k=0;k<t.complete_part_indexes.length;k++){
    const r=t.complete_part_indexes[k],b=await whole(r.complete_index),x=b.complete_part,q=byPart.get(r.ordinal);
    need(same(x,w.complete_parts[k])&&x.ordinal===r.ordinal&&x.file_ordinal===r.file_ordinal&&x.part_index===r.part_index,"complete part index and terminal "+r.ordinal);
    need(same(b.complete_start,packet.complete_start)&&same(b.complete_data_plan,id(packet.complete_plan))&&b.original_run===packet.original_run,"complete part source "+r.ordinal);
    need(["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role"].every(f=>x[f]===q[f])&&same(x.raw_identity,q.raw_identity),"complete planned interval "+r.ordinal);
    const tr=x.complete_original_transport;
    need(same(tr.complete_identity,q.raw_identity)&&same(tr.compressed_identity,q.compressed_identity)&&tr.member===q.member&&tr.role===q.role&&tr.chunks===q.chunk_count,"complete original transport "+r.ordinal);
    need(["producer_chunk_text_hash_and_roundtrip_fields_present","complete_original_chunk_fields_verified","complete_base64_and_deflate_extent_verified","Adler32_verified","whole_compressed_and_raw_SHA256_verified"].every(f=>tr[f]===true),"full transport predicates "+r.ordinal);
    need(x.complete_canonical_base64_identity.bytes===4*Math.ceil(q.raw_identity.bytes/3)&&same(id(x.complete_canonical_base64_blob),x.complete_canonical_base64_identity)&&x.complete_canonical_base64_blob.complete_remote_readback_verified===true,"whole canonical persisted base64 "+r.ordinal);
    need(b.all_original_byte_hashes_and_roundtrip_verified===true&&b.native_or_application_qualified===false,"part scope "+r.ordinal);
    indexes.set(r.ordinal,x);
  }
  const delivery=await whole(w.complete_delivery_proof,true),index=await whole(w.complete_index,true);
  need(delivery.window===n&&index.window===n&&same(index.complete_window,pw),"whole delivery and prepared window");
  need(same(index.complete_parts,pw.complete_part_ordinals.map(x=>byPart.get(x))),"whole index all planned part rows");
  need(same(index.complete_files,pw.file_ordinals.map(x=>{const f={...byFile.get(x)};delete f.complete_parts;return f;})),"whole index all file rows and exact integer physical metadata");
  need(delivery.every_arbitrary_part_independently_decoded===true&&delivery.actual_native_or_application_qualified===false&&delivery.original_ZIP_or_TAR_redecoded===false,"delivery boundaries");
  need(delivery.original16MiB_global_predicate_passed===false&&index.original16MiB_global_predicate_passed===false&&delivery.original_failure_reclassified===false&&index.original_failure_reclassified===false,"original failed global predicate retained");
  const finishing=plan.complete_files.filter(f=>f.complete_parts.length&&Math.max(...f.complete_parts.map(p=>p.window))===n),completed=[];
  need(same(t.complete_finished_files.map(x=>x.ordinal),finishing.map(x=>x.ordinal))&&t.finished_whole_file_count===finishing.length,"every finishing file accounted");
  for(const row of t.complete_finished_files){
    const f=byFile.get(row.ordinal),b=await whole(row.complete_receipt);
    need(b.status==="PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY"&&b.ordinal===f.ordinal&&b.path===f.path&&b.kind===f.kind&&same(b.complete_original_identity,f.complete_identity),"whole identity "+f.ordinal);
    need(same(b.original_physical,f.original_physical)&&b.original_mode===f.original_mode&&b.case_priority===f.case_priority,"exact physical metadata "+f.ordinal);
    need(same(b.complete_parts,f.complete_parts.map(p=>indexes.get(p.ordinal))),"all complete source parts "+f.ordinal);
    need(b.complete_parts.length===f.complete_parts.length&&b.complete_parts[0].start===0&&b.complete_parts.at(-1).end_exclusive===f.complete_identity.bytes&&b.complete_parts.every((x,k)=>k===0||x.start===b.complete_parts[k-1].end_exclusive),"whole contiguous extent and EOF "+f.ordinal);
    need(b.whole_file_SHA_and_EOF_verified===true&&b.arbitrary_bytes_not_assumed_UTF8===true&&b.all_unsafe_original_integer_lexemes_preserved_in_original_bytes===true&&b.whole_file_buffer_allocated===false&&b.numerical_semantics_checked===false&&b.native_or_application_qualified===false,"whole byte and scope predicates "+f.ordinal);
    need(row.path===f.path&&row.kind===f.kind&&same(row.complete_original_identity,f.complete_identity),"terminal whole row "+f.ordinal);
    completed.push(row);
  }
  const publications=[],labels=new Set(),readsIO=[],publicationEvents=new Map();let reusedPublications=0,freshPublications=0;
  for(let k=0;k<io.complete_events.length;k++){
    const e=io.complete_events[k];need(e.ordinal===k,"complete ordered I/O "+k);
    if(e.operation==="complete_read"){need(e.status==="PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES","actual full read "+k);readsIO.push(e.pin);continue;}
    const fresh=e.status==="PASS_ENTIRE_REMOTE_READBACK",reused=e.status==="PASS_REUSED_AFTER_ENTIRE_READBACK";
    need(e.operation==="complete_publish"&&(fresh||reused)&&e.result&&e.result.complete_remote_readback_verified===true&&same(e.identity,id(e.result))&&e.expected_git_blob_sha===e.result.blob_sha,"actual verified publication "+k);
    if(reused){const r=io.complete_events[k+1];need(r&&r.ordinal===k+1&&r.operation==="complete_read"&&r.status==="PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES"&&same(pin(r.pin),pin(e.result)),"reused publication has adjacent complete same-object readback "+k);reusedPublications++;}else freshPublications++;
    publicationEvents.set(e.label,e);
    need(typeof e.label==="string"&&!e.label.startsWith("/")&&!e.label.split("/").includes("..")&&!labels.has(e.label),"unique safe path "+k);
    labels.add(e.label);publications.push({path:packet.publication_prefix+"/"+e.label,...pin(e.result)});
  }
  need(io.all_payload_reads_and_publications_included===true&&io.closing_metadata_publications_follow_this_capture===true,"complete payload I/O capture with explicit closing metadata");
  const required=new Map();
  required.set("window-"+n+"/complete-delivery.json",w.complete_delivery_proof);
  required.set("window-"+n+"/complete-index.json",w.complete_index);
  required.set("window-"+n+"/complete-original-window.json",t.complete_window_result);
  for(const r of t.complete_part_indexes){required.set("raw-parts/"+String(r.ordinal).padStart(4,"0")+".base64",indexes.get(r.ordinal).complete_canonical_base64_blob);required.set("window-"+n+"/part-index-"+String(r.ordinal).padStart(4,"0")+".json",r.complete_index);}
  for(const r of completed)required.set("whole-files/"+String(r.ordinal).padStart(4,"0")+".json",r.complete_receipt);
  need(publications.length===required.size,"exact actual publication membership");
  for(const [label,p]of required){const found=publications.find(x=>x.path===packet.publication_prefix+"/"+label);need(found&&same(pin(found),pin(p)),"publication content "+label);}
  for(const [label,p]of [["window-"+n+"/complete-payload-IO.json",t.complete_payload_IO],["window-"+n+"/complete-terminal.json",packet.complete_terminal]]){
    const state=packet.complete_publication_states.find(x=>x.label===label);
    need(state&&state.status==="COMPLETE_LOCATOR_ONLY"&&state.complete_raw_utf8===null&&same(pin(state.result),pin(p))&&state.result.complete_remote_readback_verified===true,"closing metadata completed "+label);
    publications.push({path:packet.publication_prefix+"/"+label,...pin(p)});
  }
  const stateBySHA=new Map(),lastRoleBySHA=new Map();
  for(const state of packet.complete_publication_states){need(state&&typeof state.expected_git_blob_sha==="string"&&!stateBySHA.has(state.expected_git_blob_sha),"one original canonical journal state per whole object");stateBySHA.set(state.expected_git_blob_sha,state);}
  for(const row of publications)lastRoleBySHA.set(row.blob_sha,row);
  need(stateBySHA.size===lastRoleBySHA.size,"exact complete canonical publication journal membership");
  for(const [sha,last]of lastRoleBySHA){const state=stateBySHA.get(sha),label=last.path.slice(packet.publication_prefix.length+1),event=publicationEvents.get(label);need(state&&state.label===label&&state.status==="COMPLETE_LOCATOR_ONLY"&&same(pin(state.result),pin(last))&&same(state.identity,id(last))&&state.result.complete_remote_readback_verified===true&&state.complete_raw_utf8===null,"canonical journal preserves final role and whole identity "+sha);if(event)need((event.status==="PASS_REUSED_AFTER_ENTIRE_READBACK"?state.reused_after_full_readback===true:!Object.prototype.hasOwnProperty.call(state,"reused_after_full_readback")),"canonical final-role reuse evidence "+sha);}
  for(const row of publications){const state=stateBySHA.get(row.blob_sha);need(state&&same(pin(state.result),pin(row)),"every original publication role binds its complete canonical object "+row.path);}
  need(freshPublications+reusedPublications===publications.length-2,"all fresh and complete-readback reuse publication roles accounted");
  const newBytes=w.complete_parts.reduce((a,x)=>a+x.raw_identity.bytes,0),wholeBytes=completed.reduce((a,x)=>a+x.complete_original_identity.bytes,0);
  const priorBytes=[...prior.values()].reduce((a,x)=>a+x.raw_identity.bytes,0),completeOrdinals=new Set(completed.map(x=>x.ordinal)),outgoing=t.complete_part_indexes.filter(x=>!completeOrdinals.has(x.file_ordinal));
  need(newBytes===pw.raw_part_bytes&&newBytes+priorBytes-wholeBytes===outgoing.reduce((a,r)=>a+indexes.get(r.ordinal).raw_identity.bytes,0),"incoming new finished and deferred byte conservation");
  need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false&&outer.native_or_Torch_executed===false&&outer.numerical_semantics_executed===false,"actual result scope");
  const before=plan.complete_files.filter(f=>f.kind==="original"&&f.complete_parts.every(x=>x.window<n)),now=plan.complete_files.filter(f=>f.kind==="original"&&f.complete_parts.every(x=>x.window<=n));
  need(before.length===packet.previous_cumulative_original_files&&before.reduce((a,x)=>a+x.complete_identity.bytes,0)===packet.previous_cumulative_original_bytes,"prior cumulative plan boundary");
  need(now.length===before.length+completed.filter(x=>x.kind==="original").length&&now.reduce((a,x)=>a+x.complete_identity.bytes,0)===packet.previous_cumulative_original_bytes+wholeBytes,"new cumulative whole boundary");
  return {schema:"heptatorch.main3908.fixed1071.complete-window-metadata-review.v1",status:"PASS_COMPLETE_ACTUAL_BYTE_PUBLICATION_METADATA_ONLY",window:n,checks:checks.length,complete_checks:checks,complete_metadata_reads:reads,complete_payload_publications:publications,complete_finished_files:completed,complete_outgoing_part_indexes:outgoing,original_part_count:t.original_part_count,new_original_part_bytes:newBytes,finished_original_file_count:completed.length,finished_original_file_bytes:wholeBytes,incoming_part_count:prior.size,incoming_part_bytes:priorBytes,deferred_part_count:outgoing.length,deferred_part_bytes:newBytes+priorBytes-wholeBytes,cumulative_original_files:now.length,cumulative_original_bytes:now.reduce((a,x)=>a+x.complete_identity.bytes,0),cumulative_parts:plan.complete_parts.filter(x=>x.window<=n).length,payload_read_events:readsIO.length,payload_publication_events:publications.length-2,payload_fresh_publication_events:freshPublications,payload_reused_publication_events:reusedPublications,distinct_publication_objects:stateBySHA.size,closing_metadata_publications:2,source_only_metadata_replay:true,actual_payload_or_job_log_reread_by_this_review:false,native_or_Torch_executed:false,numerical_semantics_checked:false,full_application_qualified:false};
}
return verifyFixed1071WindowMetadata;
