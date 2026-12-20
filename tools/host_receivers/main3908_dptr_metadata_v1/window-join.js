function createDptrWindowMetadataReview(S,U) {
  "use strict";
  function review(values,identities,archiveReview,admission) {
    const C=admission.contract,W=admission.window_contract;
    const archive=values["complete-archive.json"],plan=values["complete-export-plan.json"],collection=values["complete-window-collection.json"],attempt=values["original-inline-attempt.json"];
    const archiveId=identities["complete-archive.json"],planId=identities["complete-export-plan.json"],attemptId=identities["original-inline-attempt.json"],empty=U.identity(new Uint8Array(0));
    S.same(identities["complete-window-collection.json"],C.original_collection,"fixed original collection whole identity");
    S.keys(collection,["schema","status","profile","qualification","original_complete_plan","complete_original_archive_report","preserved_original_inline_attempt","original_global_encoded_characters","original_global_encoded_cap","original_global_predicate_passed","original_global_refusal_preserved","original_failure_reclassified","complete_windows","window_count","complete_original_files","original_part_stream_count","original_whole_selected_bytes","all_original_parts_covered_once","all_window_metadata_counted","complete_source_inputs","all_application_bytes_in_complete_TAR","host_received_complete_reports","runtime_qualified","native_execution_in_transport","Torch_execution_in_transport"],"whole original window collection");
    S.need(collection.schema==="heptatorch.main3908.dptr-inline.original48.complete-window-collection.v1"&&collection.status==="PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS"&&collection.profile===W.profile&&collection.qualification==="TRANSPORT_ONLY","original window collection schema/profile/scope");
    S.same(collection.original_complete_plan,planId,"collection whole plan");
    S.same(collection.complete_original_archive_report,archiveId,"collection whole archive report");
    S.same(collection.preserved_original_inline_attempt,attemptId,"collection whole original inline failure");
    S.need(collection.original_global_encoded_characters===7376856&&collection.original_global_encoded_cap===4194304&&collection.original_global_predicate_passed===false&&collection.original_global_refusal_preserved===true&&collection.original_failure_reclassified===false,"original7376856 exceeds4194304 refusal remains FAIL");
    for(const key of ["all_original_parts_covered_once","all_window_metadata_counted","all_application_bytes_in_complete_TAR"])S.need(collection[key]===true,"original collection "+key);
    for(const key of ["host_received_complete_reports","runtime_qualified","native_execution_in_transport","Torch_execution_in_transport"])S.need(collection[key]===false,"original collection "+key+" remains false");
    S.same(collection.complete_original_files,archiveReview.nativeFiles,"all complete native report metadata rows");
    S.need(collection.original_part_stream_count===plan.complete_part_streams&&collection.original_whole_selected_bytes===plan.whole_selected_bytes,"whole native counts in collection");
    S.keys(attempt,["schema","outcome","exception_type","exception_message","complete_traceback","complete_stdout","complete_stderr","complete_stdout_physical","complete_stderr_physical","original_global_encoded_cap","original_function_unchanged","original_failure_reclassified","runtime_qualified"],"entire preserved original inline attempt");
    S.need(attempt.schema==="heptatorch.main3908.dptr-inline.original48.preserved-original-inline-attempt.v1"&&attempt.outcome==="FAIL"&&attempt.exception_type==="ValueError"&&attempt.exception_message==="unchanged complete global inline encoded cap; full archive remains"&&typeof attempt.complete_traceback==="string"&&attempt.complete_traceback.length>0,"exact complete original global-cap exception and traceback");
    S.need(attempt.original_function_unchanged===true&&attempt.original_failure_reclassified===false&&attempt.original_global_encoded_cap===4194304&&attempt.runtime_qualified===false,"original failure predicate unchanged");
    for(const name of ["stdout","stderr"]) {
      S.same(identities["original-inline."+name],empty,"complete original empty inline "+name);
      S.same(attempt["complete_"+name],empty,"original failed inline "+name+" identity");
      S.physical(attempt["complete_"+name+"_physical"],0,"complete original inline "+name+" physical");
    }
    S.need(Array.isArray(collection.complete_windows)&&collection.complete_windows.length===2&&collection.window_count===2,"all two original complete windows");
    const known={...identities,"complete-evidence.tar.gz":C.original_gzip};
    const covered=[],windowProofs=[];
    const originalPlanEncoded=7376856-archiveReview.summary.proposed_report_encoded_characters_without_plan;
    S.integer(originalPlanEncoded,8,4194304,"derived original whole plan encoded size");
    S.need(originalPlanEncoded%4===0,"whole original plan base64 length");
    let planPhysical=null;
    for(const[ordinal,row]of collection.complete_windows.entries()) {
      S.keys(row,["window","path","identity","physical","index_path","index_identity","data_stream_ordinals","complete_EOF"],"entire original window collection row");
      const fixed=C.original_window_logs[ordinal],indexName="windows/window-"+String(ordinal).padStart(4,"0")+"-index.json";
      S.same([row.window,row.path,row.identity,row.index_path],[ordinal,fixed.path,fixed.identity,indexName],"fixed original window log and index paths");
      S.physical(row.physical,row.identity.bytes,"original complete window log physical");
      S.same(row.index_identity,identities[indexName],"whole original window index");
      S.need(row.index_identity.bytes<=65536,"original whole index raw cap");
      const index=values[indexName],eof=row.complete_EOF;
      S.keys(index,["schema","qualification","profile","window","windows","original_complete_plan","original_complete_plan_physical","preserved_original_inline_attempt","complete_original_archive_report","original_selected_file_count","original_part_stream_count","original_whole_selected_bytes","original_global_encoded_characters","original_global_encoded_cap","original_global_encoded_predicate_passed","original_failure_reclassified","data_stream_ordinals","complete_streams","unchanged_original_limits","explicit_window_limits","data_plus_whole_plan_plus_whole_index_required","application_bytes_remain_in_original_complete_TAR","host_received_complete_reports","runtime_qualified"],"complete original native window index");
      S.need(index.schema==="heptatorch.main3908.dptr-inline.original48.complete-report-window.v1"&&index.qualification==="TRANSPORT_ONLY"&&index.profile===W.profile&&index.window===ordinal&&index.windows===2,"original window index profile and ordering");
      S.same(index.original_complete_plan,planId,"whole plan in original index");
      S.physical(index.original_complete_plan_physical,planId.bytes,"complete original plan physical");
      if(planPhysical!==null)S.same(index.original_complete_plan_physical,planPhysical,"same complete original plan physical across windows");
      planPhysical=index.original_complete_plan_physical;
      S.same(index.preserved_original_inline_attempt,attemptId,"original inline failure in index");
      S.same(index.complete_original_archive_report,archiveId,"whole original archive report in index");
      S.need(index.original_selected_file_count===archiveReview.nativeFiles.length&&index.original_part_stream_count===archiveReview.streams.length&&index.original_whole_selected_bytes===plan.whole_selected_bytes,"all native population in each original window index");
      S.need(index.original_global_encoded_characters===7376856&&index.original_global_encoded_cap===4194304&&index.original_global_encoded_predicate_passed===false&&index.original_failure_reclassified===false,"exact original global refusal in each index");
      S.need(index.data_plus_whole_plan_plus_whole_index_required===true&&index.application_bytes_remain_in_original_complete_TAR===true&&index.host_received_complete_reports===false&&index.runtime_qualified===false,"original window receipt and application boundaries");
      S.same(index.unchanged_original_limits,C.original_report_limits,"all original report limits");
      S.same(index.explicit_window_limits,C.original_window_limits,"all original explicit window limits");
      const ordinals=index.data_stream_ordinals;
      S.need(Array.isArray(ordinals)&&ordinals.length>0,"nonempty complete original window selection");
      for(const n of ordinals)S.integer(n,0,archiveReview.streams.length-1,"original window stream ordinal");
      S.same(ordinals,row.data_stream_ordinals,"all collection/index stream ordinals");
      S.same(index.complete_streams,ordinals.map(n=>archiveReview.streams[n]),"all complete original stream metadata once");
      S.keys(eof,["status","schema","window","windows","complete_window_index","original_complete_plan","complete_chunk_prefix","chunks","streams","data_stream_ordinals","encoded_characters","encoded_cap","all_indices_counted","original_global_predicate_passed","original_failure_reclassified","qualification"],"complete original window EOF");
      S.need(eof.status==="COMPLETE_MAIN3908_ORIGINAL48_WINDOW_EOF"&&eof.schema===index.schema&&eof.window===ordinal&&eof.windows===2,"original complete EOF schema/window");
      S.same(eof.complete_window_index,identities[indexName],"whole index in original EOF");
      S.same(eof.original_complete_plan,planId,"whole plan in original EOF");
      S.same(eof.data_stream_ordinals,ordinals,"whole data order in original EOF");
      S.need(eof.streams===ordinals.length+2&&eof.encoded_cap===4194304&&eof.all_indices_counted===true&&eof.original_global_predicate_passed===false&&eof.original_failure_reclassified===false&&eof.qualification==="TRANSPORT_ONLY","all original EOF bounds and preserved refusal");
      S.integer(eof.encoded_characters,1,4194304,"entire original window encoded size including both indices");
      const dataEncoded=ordinals.reduce((n,i)=>n+archiveReview.streams[i].complete_part.encoded_characters,0);
      const indexEncoded=eof.encoded_characters-dataEncoded-originalPlanEncoded;
      S.integer(indexEncoded,8,131072,"original full index encoded reserve");S.need(indexEncoded%4===0,"original full index base64 extent");
      const expectedChunks=Math.ceil(indexEncoded/16384)+Math.ceil(originalPlanEncoded/16384)+ordinals.reduce((n,i)=>n+Math.ceil(archiveReview.streams[i].complete_part.encoded_characters/16384),0);
      S.need(eof.chunks===expectedChunks,"all original data and both-index chunk census");
      S.fact(eof.complete_chunk_prefix,row.identity.bytes,"whole original window chunk-prefix identity");
      S.need(eof.complete_chunk_prefix.bytes+U.identity(S.canonical(eof)+"\n").bytes===row.identity.bytes,"all original window declared prefix plus complete EOF line");
      covered.push(...ordinals);known[row.path]=fixed.identity;
      windowProofs.push({window:ordinal,whole_original_log:row.identity,whole_original_index:row.index_identity,data_stream_ordinals:ordinals,complete_original_EOF:eof,declared_data_encoded_characters:dataEncoded,derived_original_plan_encoded_characters:originalPlanEncoded,derived_original_index_encoded_characters:indexEncoded,original_window_payload_bytes_received_here:false});
    }
    S.same(covered,archiveReview.streams.map((_,i)=>i),"all original native streams covered once in order");
    S.keys(known,C.ZIP_members,"all11 original ZIP member identities");
    const order=["complete-archive.json","complete-export-plan.json",...Object.keys(C.metadata_members).filter(k=>k!=="complete-archive.json"&&k!=="complete-export-plan.json")];
    const expectedSummary={complete_collection:identities["complete-window-collection.json"],complete_preserved_inline_attempt:attemptId,complete_original_metadata:order.map(name=>({name,identity:identities[name]})),complete_original_native_files:archiveReview.nativeFiles,complete_original_native_window_count:2,complete_original_native_stream_count:archiveReview.streams.length,original_global_encoded_characters:7376856,original_global_encoded_cap:4194304,original_global_predicate_passed:false,original_global_refusal_preserved:true,original_failure_reclassified:false,actual_application_payload_bytes_received:false,actual_TAR_payload_bytes_received:false,qualification:"METADATA_ONLY"};
    return {known,expectedSummary,complete_window_metadata:windowProofs,original_plan_encoded_characters:originalPlanEncoded};
  }
  return Object.freeze({review});
}
