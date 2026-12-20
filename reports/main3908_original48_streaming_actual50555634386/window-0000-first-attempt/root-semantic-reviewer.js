function reviewFirstWindowPreservation(X,U,G,parse){
 const checks=[];function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
 function stable(x){if(Array.isArray(x))return "["+x.map(stable).join(",")+"]";if(x&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}";return JSON.stringify(x);}
 function eq(a,b,label){need(stable(a)===stable(b),label);}
 const {ready,roster,verified,metadata,failure,outer,window:w}=X;
 const rows=roster.complete_files;const byPath=new Map(rows.map(r=>[r.path,r]));const bySha=new Map(verified.map(r=>[r.blob_sha,r]));
 function pinned(p,label){const v=bySha.get(p.blob_sha);need(!!v,label+" stored");need(v.bytes===p.bytes&&v.sha256===p.sha256&&v.git_blob_sha1_verified&&v.whole_eof_verified,label+" entire bytes and both identities");}
 function obj(sha){need(typeof metadata[sha]==="string","complete JSON "+sha);return parse(metadata[sha]).value;}
 const index=obj(w.complete_index.blob_sha),delivery=obj(w.complete_delivery_proof.blob_sha);
 const diagnosis=obj(ready.complete_diagnosis.blob_sha),probe=obj(ready.complete_read_only_probe.blob_sha);
 need(rows.length===565&&byPath.size===565&&verified.length===486,"565 distinct paths and 486 unique complete blobs");
 need(ready.status==="FAIL_FIRST_ATTEMPT_PRESERVED_ALL_PARTS_DURABLE_WHOLE_COMPLETION_PENDING","Ready retains first actual failure");
 need(failure.status==="FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED"&&failure.window===0,"original failure remains failure");
 const outerFailure={...outer.complete_result};delete outerFailure.complete_failure;eq(outerFailure,failure,"whole outer failure joins original failure exactly");
 eq(outer.complete_result.complete_failure,ready.complete_failure,"outer failure whole pin");
 need(w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&w.window===0&&w.actual_job===155998393412,"window0 parts-only status and actual job");
 need(w.complete_parts.length===254&&index.complete_parts.length===254&&index.complete_files.length===254,"all254 part records and original files");
 need(failure.completed_part_indexes.length===254&&failure.completed_whole_files.length===43,"original254 part indexes and43 completed files");
 need(w.checks===999&&w.complete_checks.length===999,"complete999 original transport checks retained");
 for(const [k,p] of Object.entries(w.complete_official_input_identities)){const q=failure.complete_official_originals[k];pinned(q,"official "+k);eq(p,{bytes:q.bytes,sha256:q.sha256},"original official failure binding "+k);}
 for(const k of ["complete_diagnosis","complete_original_window_result","complete_failure","complete_outer_result","complete_read_only_probe"])pinned(ready[k],k);
 for(const [k,p] of [["window",failure.complete_window_result],["index",w.complete_index],["delivery",w.complete_delivery_proof],["start",failure.complete_start]])pinned(p,k);
 eq(failure.complete_window_result,ready.complete_original_window_result,"window full pin joined failure");
 eq(index.whole_data_plan,delivery.complete_data_plan,"index and delivery exact original plan");
 const base=rows.find(r=>r.role==="complete-start").path.replace(/START\.json$/,"");let rawBytes=0;
 const ordinalSet=new Set(),fileSet=new Set();
 for(let i=0;i<254;i++){
  const p=w.complete_parts[i],o=index.complete_parts[i],fp=failure.completed_part_indexes[i];
  need(p.ordinal===i&&o.ordinal===i&&fp.ordinal===i,"ordered part ordinal "+i);ordinalSet.add(p.ordinal);fileSet.add(p.file_ordinal);
  for(const k of ["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])eq(p[k],o[k],"original part "+i+" "+k);
  eq(p.complete_original_transport.complete_identity,p.raw_identity,"transport complete raw identity "+i);
  eq(p.complete_original_transport.compressed_identity,o.compressed_identity,"transport compressed identity "+i);
  need(p.complete_original_transport.chunks===o.chunk_count,"original chunk count "+i);
  need(p.raw_identity.bytes===p.end_exclusive-p.start&&p.raw_identity.bytes<=675000,"bounded contiguous raw extent "+i);
  need(p.complete_canonical_base64_identity.bytes===4*Math.ceil(p.raw_identity.bytes/3),"canonical base64 length "+i);
  pinned(p.complete_canonical_base64_blob,"part "+i);
  eq(p.complete_canonical_base64_identity,{bytes:p.complete_canonical_base64_blob.bytes,sha256:p.complete_canonical_base64_blob.sha256},"base64 identity "+i);
  const rawRow=byPath.get(base+"raw-parts/"+String(i).padStart(4,"0")+".base64");
  need(!!rawRow&&rawRow.blob_sha===p.complete_canonical_base64_blob.blob_sha,"raw part publication path "+i);
  const ixRow=byPath.get(base+"part-indices/"+String(i).padStart(4,"0")+".json");
  need(!!ixRow,"part index publication path "+i);
  pinned(fp.complete_index,"durable index "+i);need(fp.complete_index.blob_sha===ixRow.blob_sha,"failure durable index path "+i);
  const ix=obj(ixRow.blob_sha);eq(ix.complete_part,p,"durable full part equality "+i);eq(ix.complete_start,failure.complete_start,"durable start "+i);
  eq(ix.complete_data_plan,index.whole_data_plan,"durable original plan "+i);
  need(ix.all_original_byte_hashes_and_roundtrip_verified===true&&ix.native_or_application_qualified===false,"durable bytes-only scope "+i);
  rawBytes+=p.raw_identity.bytes;
 }
 need(ordinalSet.size===254&&fileSet.size===254,"one exact file part per distinct window0 file");
 need(rawBytes===22355869&&rawBytes===ready.original_raw_part_bytes,"all original raw part bytes22355869");
 for(let i=0;i<43;i++){
  const f=failure.completed_whole_files[i],row=byPath.get(base+"whole-files/"+String(i).padStart(4,"0")+".json");
  need(f.ordinal===i&&row&&row.blob_sha===f.complete_receipt.blob_sha,"whole receipt order and path "+i);pinned(f.complete_receipt,"whole receipt "+i);
  const v=obj(row.blob_sha),original=index.complete_files.find(z=>z.ordinal===i);
  for(const k of ["ordinal","kind","path","original_mode","original_physical","case_priority"])eq(v[k],original[k],"whole original "+i+" "+k);
  eq(v.complete_original_identity,original.complete_identity,"whole original exact identity "+i);
  eq(f.complete_original_identity,original.complete_identity,"failure original exact identity "+i);
  eq(v.complete_parts,w.complete_parts.filter(z=>z.file_ordinal===i),"whole complete parts "+i);
  need(v.status==="PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY"&&v.whole_file_SHA_and_EOF_verified===true,"whole original SHA EOF completion "+i);
  need(v.arbitrary_bytes_not_assumed_UTF8===true&&v.whole_file_buffer_allocated===false&&v.numerical_semantics_checked===false&&v.native_or_application_qualified===false,"whole receipt exact bytes-only boundary "+i);
 }
 const io=failure.complete_IO_before_failure_export;need(io.length===682,"entire682 IO records");
 for(let i=0;i<io.length;i++){need(io[i].ordinal===i,"exact IO ordinal "+i);if(i<681)need(["PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES","PASS_ENTIRE_REMOTE_READBACK","PASS_REUSED_AFTER_ENTIRE_READBACK"].includes(io[i].status),"completed original IO "+i);}
 const last=io[681];need(last.operation==="complete_read"&&last.status==="STARTED","failure is original read without completed response");
 eq(last.pin,w.complete_parts[43].complete_canonical_base64_blob,"first incomplete read is file43");
 need(io[680].operation==="complete_publish"&&io[680].result.blob_sha===failure.completed_whole_files[42].complete_receipt.blob_sha,"last completed mutation is known whole42");
 need(diagnosis.first_failed_tool_response_persisted===false&&probe.original_first_failed_tool_payload_not_persisted===true,"missing first failed tool payload explicitly retained");
 const probeRaw=probe.complete_tool_response.structuredContent.content;need(typeof probeRaw==="string","subsequent read-only probe whole tool content");
 eq(U.identity(probeRaw),{bytes:last.pin.bytes,sha256:last.pin.sha256},"subsequent full read-only content matches exact part");need(G(probeRaw,U)===last.pin.blob_sha,"subsequent read-only exact Git SHA");
 need(probe.original_inflate_calls===0&&probe.original_window_restarted===false&&probe.whole_file_hash_continuation_performed===false,"read-only probe did not restart original decoding or complete43");
 for(const [label,v] of [["window",w],["index",index],["delivery",delivery]])need(v.original_failure_reclassified===false,label+" original failure not reclassified");
 need(w.original16MiB_global_predicate_passed===false&&w.native_or_Torch_executed===false&&w.application_qualified===false,"no global16MiB/native/application claim");
 need(ready.full_qualification===false&&ready.whole_files_completed===43&&ready.remaining_whole_files===211,"explicit43 completed211 pending and no full qualification");
 need(failure.originalZIP_or_TAR_redecoded===false&&failure.native_or_Torch_executed===false,"no original ZIP or native reexecution");
 return {schema:"heptatorch.main3908.fixed1071.window0-root-partial-preservation-review.v1",status:"PASS_COMPLETE_PARTIAL_FAILURE_PRESERVATION_ONLY",checks:checks.length,complete_checks:checks,publication_paths:565,unique_complete_blobs:486,original_parts:254,original_raw_bytes:rawBytes,completed_whole_files:43,pending_whole_files:211,first_failure_unchanged:true,first_failed_tool_response_available:false,subsequent_read_only_probe_verified:true,original_decode_repeated:false,native_or_application_qualified:false};
}