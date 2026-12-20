function createDptrMetadataExecution(S,U,fixed,Transport,Semantic) {
  "use strict";
  let spent=false;
  function expectedStart(c) {
    return {schema:"heptatorch.main3908.dptr-inline.metadata-host-start.v1",status:"STARTED",profile:c.profile_pin,fixed_inputs:c.fixed_inputs_pin,bare_input_identity:c.bare_input_identity,metadata_run:{run_id:fixed.metadata_run.run_id,job_id:fixed.metadata_run.job_id,head:fixed.metadata_run.head,attempt:1},whole_log:{bytes:fixed.whole_log.bytes,sha256:fixed.whole_log.sha256},execute_actual_metadata_bytes:true,archive_download_or_decode:false,native_or_Torch_execution:false,previous_actual_attempt_reused:false};
  }
  async function execute(context,admission,raws,logRaw,io) {
    S.need(context.execute_actual_metadata_bytes===true,"actual decoding requires explicit opt-in");
    S.need(!spent,"one actual attempt per prepared receiver");spent=true;
    const publications=[],events=[],captureFailures=[];let stage="admit-durable-START",current=null,decodeReturned=false,completeSemantic=null;
    function capture(record) { S.need(typeof io.capture==="function","complete synchronous capture callback");const r=io.capture(record);S.need(!(r&&typeof r.then==="function"),"capture must complete synchronously"); }
    function ioState() {try{return typeof io.snapshot==="function"?io.snapshot():null;}catch(e){return {snapshot_failure:S.error(e),original_exception_not_replaced:true};}}
    async function persist(path,bytes,details) {
      const original=bytes.slice(),identity=U.identity(original);current={path,kind:details.kind,identity};
      S.need(original.length<=fixed.quotas.host_maximum_complete_file_bytes,"fixed complete metadata storage extent");
      capture({kind:"complete-original-bytes-before-publication",path,identity,complete_bytes:original.slice(),complete_details:S.clone(details)});
      events.push({ordinal:events.length,status:"PUBLICATION_STARTED",path,identity,kind:details.kind});
      let receipt;
      try {
        receipt=await io.publishOriginal(path,original.slice(),S.clone(details));
        capture({kind:"complete-original-publication-return",path,identity,complete_response:receipt});
        S.need(receipt&&typeof receipt==="object","complete publication receipt");
        S.same(receipt.identity,identity,"published original identity");
        const readback=await io.readPublished(receipt);
        capture({kind:"complete-original-readback-return",path,identity,complete_response:readback});
        S.need(readback instanceof Uint8Array,"complete published original readback bytes");
        S.whole(readback,identity,"whole durable original readback "+path);
        S.whole(bytes,identity,"source bytes unchanged across publication "+path);
      }catch(e){try{capture({kind:"complete-original-publication-or-readback-failure",path,identity,complete_error:S.error(e),complete_IO:ioState(),unknown_outcome_must_be_resolved_read_only:true,automatic_retry:false});}catch(captureError){captureFailures.push(S.error(captureError));}throw e;}
      const result={path,identity,complete_publication:receipt,full_remote_byte_readback_verified:true};
      publications.push(result);events.push({ordinal:events.length,status:"PUBLICATION_AND_READBACK_COMPLETED",path,identity,kind:details.kind});current=null;return result;
    }
    try {
      S.need(typeof io.readBlobRaw==="function"&&typeof io.publishOriginal==="function"&&typeof io.readPublished==="function"&&typeof io.snapshot==="function","complete original read/publish/readback/IO interfaces");
      S.need(context.execution_start&&context.root_authorization,"durable START and explicit Root authorization locators");
      const startRaw=await io.readBlobRaw(context.execution_start);
      capture({kind:"complete-START-readback",pin:context.execution_start,complete_raw:startRaw});
      S.whole(startRaw,context.execution_start,"whole durable START");
      const start=S.parse(startRaw,"complete actual START").value;S.same(start,expectedStart(context),"every exact START field");
      const authRaw=await io.readBlobRaw(context.root_authorization);
      capture({kind:"complete-Root-authorization-readback",pin:context.root_authorization,complete_raw:authRaw});
      S.whole(authRaw,context.root_authorization,"whole Root authorization");
      const auth=S.parse(authRaw,"complete Root authorization").value;
      S.need(auth.schema==="heptatorch.main3908.dptr-inline.metadata-host-root-authorization.v1"&&auth.status==="GO_EXACTLY_ONCE_COMPLETE_METADATA"&&auth.actual_executor==="root"&&auth.no_original_ZIP_or_TAR_decode===true&&auth.no_native_or_Torch_execution===true,"exact Root execution scope");
      S.same(auth.profile,context.profile_pin,"authorized complete profile");S.same(auth.fixed_inputs,context.fixed_inputs_pin,"authorized complete fixed inputs");S.same(auth.bare_input_identity,context.bare_input_identity,"authorized exact input");S.same(auth.whole_log,start.whole_log,"authorized fixed log");S.same(auth.metadata_run,start.metadata_run,"authorized actual metadata run");S.need(auth.prior_actual_attempt===null,"first host decode only; no automatic continuation");
      if(logRaw===null){logRaw=await io.readBlobRaw(fixed.whole_log);capture({kind:"complete-frozen-log-readback-after-START",pin:fixed.whole_log,complete_raw:logRaw});}
      S.whole(logRaw,fixed.whole_log,"actual fixed whole log");
      capture({kind:"complete-actual-input-admission",complete_start:start,complete_authorization:auth,profile:context.profile_pin,fixed_inputs:context.fixed_inputs_pin,bare_input_identity:context.bare_input_identity});
      stage="receive-original26-streams";
      const transport=await Transport.receive(logRaw,admission.contract,persist);decodeReturned=true;
      S.need(transport.complete_transport_proofs.length===26&&transport.complete_part_receipts.length===25&&transport.complete_file_receipts.length===22,"inventory/25 raw parts/22 whole files durably completed");
      stage="complete-metadata-semantic-review";
      const semantic=Semantic.review(transport,admission,raws);completeSemantic=semantic;stage="terminal";
      const result={schema:"heptatorch.main3908.dptr-inline.metadata-host-complete-attempt.v1",status:"PASS_COMPLETE22_ORIGINAL_METADATA_ONLY",complete_START:context.execution_start,complete_Root_authorization:context.root_authorization,profile:context.profile_pin,fixed_inputs:context.fixed_inputs_pin,bare_input_identity:context.bare_input_identity,whole_original_log:{bytes:fixed.whole_log.bytes,sha256:fixed.whole_log.sha256},complete_inventory:transport.inventory,complete_inventory_receipt:transport.inventory_receipt,complete_original_terminal:transport.terminal,complete_raw_part_receipts:transport.complete_part_receipts,complete_original_file_receipts:transport.complete_file_receipts,complete_transport_proofs:transport.complete_transport_proofs,complete_original_header_inspection:transport.header_inspection,complete_semantic_result:semantic,complete_publications:publications,complete_progress_events:events,complete_IO:ioState(),actual_stream_decode_count:26,actual_original_files:22,original_ZIP_or_TAR_reopened:false,original_native_or_Torch_reexecuted:false,original_global_refusal_preserved:true,original_failure_reclassified:false,native_qualified:false,source_image_qualified:false,full_original_qualification:false,qualification:"HOLD_NATIVE_AND_APPLICATION_PAYLOADS_NOT_RECEIVED",automatic_retry:false,local_guard_spent:true,cross_runtime_guard_is_not_claimed:true};
      capture({kind:"complete-terminal-before-outer-freeze",complete_result:result});
      for(const k of Object.keys(transport.fileBytes))transport.fileBytes[k]=null;
      return result;
    }catch(e){
      const result={schema:"heptatorch.main3908.dptr-inline.metadata-host-complete-attempt.v1",status:"FAIL_COMPLETE_METADATA_ATTEMPT_PRESERVED",stage,current,complete_error:S.error(e),complete_capture_failures:captureFailures,complete_semantic_result_if_finished:completeSemantic,complete_START:context.execution_start||null,complete_Root_authorization:context.root_authorization||null,profile:context.profile_pin,fixed_inputs:context.fixed_inputs_pin,bare_input_identity:context.bare_input_identity,whole_original_log:{bytes:fixed.whole_log.bytes,sha256:fixed.whole_log.sha256},complete_publications:publications,complete_progress_events:events,complete_IO:ioState(),all_transport_streams_returned:decodeReturned,actual_stream_decode_count:decodeReturned?26:null,unknown_mutation_requires_read_only_resolution:true,automatic_retry:false,local_guard_spent:true,cross_runtime_guard_is_not_claimed:true,original_ZIP_or_TAR_reopened:false,original_native_or_Torch_reexecuted:false,native_qualified:false,source_image_qualified:false,full_original_qualification:false,qualification:"HOLD"};
      try{capture({kind:"complete-failure-before-outer-freeze",complete_result:result});}catch(x){result.complete_terminal_capture_failure=S.error(x);}return result;
    }
  }
  return Object.freeze({expectedStart,execute,localGuardSpent:()=>spent});
}
