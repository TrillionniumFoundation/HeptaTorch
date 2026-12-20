function reviewMain3908Fixed1071HostSource(input,U){
"use strict";
const checks=[];function need(v,n){if(!v)throw Error("fixed1071 finite source review: "+n);checks.push(n);}
const files=input.complete_sources;for(const[name,row]of Object.entries(files)){const h=U.identity(row.raw);need(h.bytes===row.identity.bytes&&h.sha256===row.identity.sha256,"entire frozen source "+name);}
const T=files.producer_transport.raw,D=files.producer_delivery.raw,R=files.producer_receive.raw,W=files.window.raw,E=files.executor.raw,B=files.bounded_publication.raw,L=files.loader.raw,J=files.collection_join.raw;
for(const[name,value]of Object.entries({RAW_PART:675000,MAX_STREAM:1048576,MAX_FILE:16777216,MAX_SELECTED:67108864,MAX_ENCODED:4194304,DATA_ALLOCATION:3145728,INDEX_ALLOCATION:524288,DELIVERY_ALLOCATION:524288,CHUNK:16384,MAX_WINDOWS:64,MAX_FILES:256,MAX_WINDOW_LOG:16777216})){
 need(T.includes(name+" = "+value),"complete original fixed producer limit "+name);
}
for(const field of ["schema","window","complete_source_lock","complete_sources_before","complete_sources_after","complete_actual_before_official","complete_actual_after_official","complete_handoff_manifest","complete_data_plan","complete_window_collection","complete_handoff_readbacks","complete_window_index","complete_window_log","every_arbitrary_part_independently_decoded","original_failure_reclassified","original16MiB_global_predicate_passed","original_ZIP_or_TAR_redecoded","whole_original_file_completion_requires_all_parts","actual_native_or_application_qualified"]){
 need(D.includes(field+"=")&&W.includes(field),"complete producer proof field consumed without a guessed alternative "+field);
}
for(const field of ["complete_delivery_proof","complete_encoded_characters_including_all_indices_and_proof","complete_chunk_count","complete_raw_part_bytes","complete_raw_bytes_including_index_and_proof","complete_whole_file_reference_bytes_including_index_and_proof","complete_files_including_index_and_proof"]){
 need(D.includes(field+"=")&&W.includes("end."+field),"complete actual delivery EOF count "+field);
}
need(R.includes('result[name] = dict(identity=identity(current), physical=state)')&&W.includes('eq(r.identity,pin)')&&W.includes('physical(r.physical,pin.bytes'),"exact original source snapshot identity/physical interface");
for(const name of ["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"])need(W.includes('"'+name+'"'),"all physical fields retained "+name);
need(W.includes('eq(Object.keys(v),["exact_integer"])')&&W.includes('Number.isSafeInteger(v)'),"unsafe original integer lexemes preserved, not Number-cast");
need(W.includes('proofEncoded<=524288&&indexEncoded<=524288&&dataEncoded<=3145728&&proofEncoded+indexEncoded+dataEncoded<=4194304')&&W.includes('rawTotal<=67108864&&referenceTotal<=67108864&&fileRows.length+2<=256'),"all metadata included in original byte/encoded/count bounds");
need(W.includes('maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304')&&W.includes('chunkCharacters:16384,chunkMetadata:true'),"unchanged strict12 decoder exact call interface");
need(W.includes('transport.decodeChunks(all,p.member,p.role,p.raw_identity,fmt)')&&W.includes('got.proof.compressed_identity')&&W.includes('p.chunk_count')&&W.includes('p.encoded_characters'),"every entire original encoded stream and original compressed identity bound");
need(W.includes('const encoded=base64(got.bytes)')&&W.includes('encoded.length<=900000')&&W.includes('await io.capturePart(receipt)'),"arbitrary bytes canonical-base64 persisted with immediate awaited part checkpoint");
need(W.includes('const preparedRaw=rawLines.join("");need(eq(U.identity(preparedRaw),cw.complete_log)')&&W.includes('rawLines.push(raw+"\\n")'),"whole original prepared log checked using original line bytes, not reserialized integers");
need(W.includes('if(base64(bytes)!==raw||!eq(U.identity(bytes),e.raw_identity))')&&W.includes('hash.update(bytes)')&&W.includes('hash.finish()')&&W.includes('offset!==f.complete_identity.bytes'),"whole-file streaming re-read, exact part bytes, SHA and EOF");
need(W.includes('whole_file_buffer_allocated:false')&&W.includes('arbitrary_bytes_not_assumed_UTF8:true'),"no aggregate original-file UTF8 conversion or buffer");
need(E.includes('durable complete START is required, not created automatically')&&E.includes('need(!load(guardPrefix+n)'),"durable explicit start and no repeated window attempt");
need(E.includes('await publication.read(input.execution_start)')&&E.includes('start.one_original_decoding_attempt_only===true'),"full readback of fixed durable single-attempt start");
need(E.includes('if(!options||options.execute_actual_window_bytes!==true)')&&E.includes('original_log_reads:0,original_stream_decodes:0,original_byte_publications:0'),"pending entry has no actual window read/codec/publication");
need(E.includes('await publication.publish(raw,"window-"+n+"/part-index-')&&E.includes('store("R1071:PART_INDEX_PENDING:"+receipt.ordinal,null)'),"complete individual part index remote frozen before releasing its local raw capture");
need(E.includes('Math.max(...d.plan.complete_files[o].complete_parts.map(p=>p.window))===n')&&E.includes('exact complete earlier parts required by finishing whole files'),"cross-window originals finish only after their exact entire interval population");
need(E.includes('const complete=await Window.finalizeFile')&&E.includes('complete_receipt:complete.complete_receipt_blob'),"full-file completion uses real entire saved byte reader");
need(E.includes('actual.complete_originals=null')&&E.includes('complete_raw:null'),"large originals released after complete immutable result capture");
need(E.includes('FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED')&&E.includes('unknown_create_outcomes_require_read_only_probe:true')&&E.includes('no_decoder_or_mutation_retried:true'),"failure retains completed indexes and stops without automatic re-decoding");
need(B.includes('complete_raw_utf8:raw')&&B.includes('await Original.publish(raw,label)')&&B.includes('complete_raw_utf8:null'),"publisher captures entire bytes before mutation and releases only after complete original readback");
need(B.includes('PRIOR_UNKNOWN_NO_MUTATION')&&B.includes('throw Error("prior publication outcome unresolved; do not create or retry")'),"prior unknown create outcome cannot be silently retried");
need(B.includes('const original=await read(previous.result);need(original===raw')&&B.includes('PASS_REUSED_AFTER_ENTIRE_READBACK'),"immutable duplicate content is fully read and never blindly recreated");
need(L.includes('Promise.allSettled')&&L.includes('verify(a.text,a.pin,a.name)')&&L.includes('original.gitBlobSha(a.text)===a.pin.blob_sha'),"all complete metadata/source reads independently checked and failures inspected");
need(L.includes('metadata.complete_raw=null')&&L.includes('pending host must not read actual window or raw bytes'),"fixed metadata admitted before separate actual-byte execution");
for(const count of ["windowPins.length===16","parts.size===1333&&fileRows.size===1086","originalBytes===231463063","proofBytes===12126006","caseFiles===672","caseBytes===58477200","originalParts===1301"])need(J.includes(count),"full collection preserves fixed actual population "+count);
need(J.includes('eq(r.complete_parts,expected.complete_parts.map(p=>parts.get(p.ordinal)))')&&J.includes('all_unsafe_original_integer_lexemes_preserved_in_original_bytes'),"all final original whole-file receipts retain every exact interval and original integer bytes");
need(J.includes('numerical_semantics_checked:false')&&J.includes('full_native_or_application_qualification:false'),"complete original bytes never transfer numerical qualification");
return{schema:"heptatorch.main3908.fixed1071.finite-host-source-review.v1",status:"PASS_FINITE_SOURCE_INTERFACE_ONLY",checks:checks.length,complete_checks:checks,complete_source_identities:Object.fromEntries(Object.entries(files).map(([n,v])=>[n,v.identity])),complete_producer_byte_budgets_retained:true,original_window_bytes_decoded:false,original_archive_received_again:false,source_control_limitations:["Static source/API review plus separate nonnative persistence controls.","Complete original delivery bytes require an explicit reviewed START for each window.","No numerical/native/Torch qualification is produced."]};
}
