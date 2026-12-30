function verifyWholeOriginal32Transport(q,parts,batches,streams,state,archive){
 const E=eval("("+load("pythonStyleJSON")+")"),S=eval("("+load("r54Original32StreamingSHA256Code")+")")(),need=(v,m)=>{if(!v)throw Error(m);};
 const source={path:"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-r54-c8fd-source-v5-actual-v2/COMPLETE_RESULT.json.zlib",bytes:31749371,sha256:"30b685737fe9d7ed71340532c8b8cfffd76afddb42dace99fdee23b1c0e7ab24"},decoded={bytes:42306867,sha256:"2a4c1dbd76692f72bb5b8a0c6b9f9193fa6ff3cf6b8ae70e56cf3aed55e7953b"};
 need(E(q.source)===E(source)&&E(q.declared_decoded)===E(decoded),"entire declared source identities");
 need(q.status==="PASS_COMPLETE_ORIGINAL_COMPRESSED_RESULT_AND_ALL_EXACT_BASE64_PAGES"&&q.complete_page_inverse===true&&q.complete_part_reconstruction===true&&q.complete_original_input_reads===2&&q.original32_rerun===false&&q.decoded_verified_here===false&&q.SOURCE_model_compiler_linker_native_executed===false,"whole actual paging scope");
 need(q.parts.length===44&&q.pages.length===690&&q.part_count===44&&q.page_count===690&&q.page_bytes===46080&&q.pages_per_part===16&&parts.length===44&&streams.length===44&&batches.length===173,"complete original transport population");
 let offset=0,pageIndex=0,batchIndex=0,previous=S.initial();const files=new Set(),receipts=new Set(),envelopes=new Set();
 for(let i=0;i<44;i++){
  const p=q.parts[i],r=parts[i],stream=streams[i];
  const first=i*16,count=Math.min(16,690-first),startPage=pageIndex,endPage=first+count,partOffset=first*46080,partBytes=Math.min(16*46080,source.bytes-partOffset);let consumedRawBytes=0;
  need(pageIndex===first&&p.first_page===first&&r.first_page===first&&p.page_count===count&&r.page_count===count&&p.offset===partOffset&&r.offset===partOffset&&p.raw.bytes===partBytes&&r.raw.bytes===partBytes,"exact fixed part boundaries");
  need(p.part_index===i&&r.part_index===i&&p.offset===offset&&r.offset===offset&&p.first_page===pageIndex&&r.first_page===pageIndex&&p.page_count===r.page_count&&E(p.raw)===E(r.raw),"ordered complete part boundaries");
  need(E(p.expected_envelope)===E(r.envelope)&&p.envelope_materialized_on_H===false&&/^[0-9a-f]{40}$/.test(r.envelope.git_blob)&&!envelopes.has(r.envelope.git_blob),"exact original expected Git envelope");envelopes.add(r.envelope.git_blob);
  need(r.original_MCP_batches.length===Math.ceil(p.page_count/4),"all original part MCP batches");
  for(const br of r.original_MCP_batches){
   const global=batches[batchIndex++];need(E(br)===E(global)&&br.first_page===pageIndex&&br.page_count===br.pages.length&&br.page_count===Math.min(4,endPage-pageIndex),"all original complete batch receipts");
   need(/^[0-9a-f]{40}$/.test(br.receipt.git_blob)&&!receipts.has(br.receipt.git_blob),"independent original MCP identity");receipts.add(br.receipt.git_blob);
   for(const f of br.pages){
    const expected=q.pages[pageIndex],pageOffset=pageIndex*46080,rawBytes=Math.min(46080,source.bytes-pageOffset);
    need(rawBytes>0&&expected.offset===pageOffset&&expected.raw.bytes===rawBytes&&f.raw.bytes===rawBytes&&expected.file.bytes===4*Math.ceil(rawBytes/3)&&f.bytes===4*Math.ceil(rawBytes/3),"exact raw page and unwrapped base64 lengths");consumedRawBytes+=rawBytes;
    need(f.page_index===pageIndex&&expected.page_index===pageIndex&&expected.offset===pageIndex*46080&&f.path===expected.file.path&&f.bytes===expected.file.bytes&&f.sha256===expected.file.sha256&&E(f.raw)===E(expected.raw)&&typeof f.version==="string"&&f.version.length>0&&!files.has(f.path),"entire page identity and immutable version");
    files.add(f.path);pageIndex++;
   }
  }
  need(pageIndex-startPage===count&&pageIndex===endPage&&consumedRawBytes===partBytes,"complete part page consumption and raw byte sum");
  need(stream.part_index===i&&stream.offset===offset&&E(stream.raw)===E(r.raw)&&E(stream.before)===E(previous)&&stream.after.n===offset+r.raw.bytes&&E(stream.source_unchanged)===E(source)&&stream.decoded_result_not_constructed===true&&S.finish(stream.after)===stream.prefix_sha256,"whole contiguous compression hash state");
  previous=stream.after;offset+=r.raw.bytes;
 }
 need(offset===31749371&&pageIndex===690&&batchIndex===173&&files.size===690&&receipts.size===173&&envelopes.size===44&&E(state)===E(previous)&&S.finish(state)===source.sha256,"whole original compressed bytes SHA256");
 need(archive.status==="PASS_COMPLETE_ALL32_GENUINE_ACTUAL_ARTIFACT_READBACK_ONLY"&&archive.controls_executed===32&&archive.controls_passed===32&&archive.all32_complete_mutation_inverses_checked===true&&E(archive.complete_result.compressed)===E(source)&&E(archive.complete_result.decoded)===E(decoded)&&E(archive.old_message_check_mismatches)===E([16,27])&&archive.old_first_failure_id===16,"separate authoritative complete decoded readback");
 return {schema:"r54.c8fd.original32-v2-complete-transport-verification.v2",status:"PASS_ALL690_PAGES_44_EXACT_GIT_ENVELOPES_AND_WHOLE_ORIGINAL_COMPRESSED_SHA256",source,decoded_verified_by_root_archive:decoded,page_count:690,part_count:44,original_batch_MCP_count:173,whole_compressed_sha256:S.finish(state),all_original_expected_envelope_bytes_and_Git_identities_equal:true,complete_input_page_order_and_offsets_equal:true,exact_part_page_count_raw_sum_and_unwrapped_base64_lengths:true,all_original_H_responses_retained:true,streaming_SHA256_without_whole_compressed_buffer:true,final_helper_rechecks_recorded_stream_state_chain:true,raw_part_bytes_hashed_by_previous_actual_publishers:true,whole_result_JSON_tree_constructed_here:false,models_or_SOURCE_or_original32_reexecuted:false,actual_original32_controls:32,actual_original32_passed:32,root_current_message_mismatches:[16,27],root_first_old_archive_failure:16,full_PyTorch_qualification:null};
}