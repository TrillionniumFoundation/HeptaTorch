function createMainThreadDiagnosticPreservation(H) {
  "use strict";
  const FIXED = {"reader":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/collector-readback-v1/read_capture.js","blob_sha":"e4494db2d7462dea71e3ee3fd7986b15101c5558","bytes":73252,"sha256":"277cebae388617d5825edae7988418acd8da40a1e0ccdfdf8d039c337144ad19"},"reader_input_template":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/collector-readback-v1/input-template.json","blob_sha":"424c952cd116cfd11fa70dc8ccde02bdd318ebb0","bytes":42736,"sha256":"3f4406e2dbcd2598dd3958bcc17299dc923656261ef22f173d62ac8a17eb0232"},"saver":{"path":"continuation/actual_main4400_cfg_reuse_source_cold_readback_v1/actual-run51844703399-job160283331687/root-preserve-original-bodies.js","blob_sha":"77f605ef163852c4f77162bff73dabffa7a88f4c","bytes":7105,"sha256":"615233cbd9062d3f52f59572756426133da8b5dcc5208eb28f54838045cf5d62"},"strict_integer_codec":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"capture_factory_source":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"binding_plan":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/collector-readback-v1/future-actual-binding-plan.json","blob_sha":"907e846c665fcb9fbf969e6250d5e6a3d496592d","bytes":5074,"sha256":"7cfc23b3e4ccf708a168ae4c1c6a05d412fe2bb70b6a07ea3169586628f4901e"},"capture_caller_contract":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"13e553e2907d6ddac4e0b8566451588dd48b0bd5","bytes":7851,"sha256":"a974c05d45f23c4e04b5b6c12fb5ba1e1a67c05331d09dab095dce7d390257d4"}};
  const INPUT_CHANGES = ["target","capture_binding","workflow","binding_complete","activation_binding","registered_target","capture_spec","actual_invocation_registry","preparation_sources","required_future_binding"];
  const KEYS = ["blob_sha", "bytes", "sha256"];
  const TARGET_KEYS = ["repository","ref","run_id","run_attempt","job_id","head_sha",
    "workflow_path","job_name","capture_prefix","workflow_name"];
  const OPTIONAL_ROLES = ["build-source-batch-main-thread-samples-jsonl",
    "build-source-batch-read-main-thread-samples-jsonl"];
  let invocationStarted = false;
  function need(ok, message) {
    if (!ok) throw Error("main-thread-diagnostic-preservation: " + message);
  }
  function same(a, b) {
    if (typeof a !== typeof b) return false;
    if (Object.is(a, b)) return true;
    if (a === null || b === null || typeof a !== "object" ||
        Array.isArray(a) !== Array.isArray(b)) return false;
    const ak=Object.keys(a).sort(), bk=Object.keys(b).sort();
    return ak.length===bk.length && ak.every((key,n)=>key===bk[n] && same(a[key],b[key]));
  }
  function sameID(a,b) { return !!a && !!b && KEYS.every(key=>a[key]===b[key]); }
  function path(value) {
    return typeof value==="string" && value.startsWith("continuation/") &&
      !value.includes("\\") && !value.includes("\0") &&
      !value.startsWith("/") && value.split("/").every(x=>x!=="" && x!=="." && x!=="..");
  }
  function pin(value) {
    need(value && path(value.path) && /^[0-9a-f]{40}$/.test(value.blob_sha) &&
      /^[0-9a-f]{64}$/.test(value.sha256) &&
      Number.isSafeInteger(value.bytes) && value.bytes>=0, "complete immutable source pin");
  }
  async function whole(IO,value) {
    pin(value);
    const raw=await IO.read(value);
    need(typeof raw==="string" && sameID(H.identity(raw),value), "whole three-identity source "+value.path);
    return raw;
  }
  function safe(codec, raw, label) {
    const parsed=codec.parseBody(raw);
    need(parsed.unsafe_integer_lexemes.length===0, "safe exact binding metadata "+label);
    return parsed.value;
  }
  async function readAndPreserve(IO,bindingPin,capturePin,onSeal) {
    need(!invocationStarted, "this factory invocation is already CLOSED; no retry");
    invocationStarted=true;
    // This guard is only local. Root must first publish and close the separate
    // capture-only original GET, then independently review/release and durably
    // reserve this saved-capture consumer. Original combined entry/saver stay
    // uncalled. A thrown or lost consumer return closes without retry.
    need(H && typeof H.identity==="function" && IO &&
      typeof IO.read==="function" && typeof IO.put==="function" &&
      typeof IO.forCapture==="function" && typeof IO.stats==="function" &&
      same(IO.evidence_cache_policy,{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}) &&
      typeof onSeal==="function", "bare no-cache IO and awaited durable root journal");
    async function journalThenRead(event) {
      await onSeal(event);
      if (event && event.pin) await whole(IO,event.pin);
    }
    const bindingRaw=await whole(IO,bindingPin), B=JSON.parse(bindingRaw);
    need(B.schema==="heptatorch.main-thread-diagnostic.reader-preservation-binding.v1" &&
      B.state==="BOUND_SAVED_CAPTURE_CONSUMER_AWAITING_SEPARATE_ROOT_RELEASE" && B.binding_complete===true &&
      B.capture===null && B.actual_execution_claimed===false &&
      B.target && B.registered_target && B.reader_input && B.capture_spec &&
      typeof B.preservation_prefix==="string",
      "UNBOUND preparation cannot read a capture or instantiate the reader");
    for (const [key,value] of Object.entries(FIXED))
      need(same(B[key],value),"fixed unchanged dependency "+key);
    const T=B.target;
    need(same(Object.keys(T).sort(),TARGET_KEYS.slice().sort()) &&
      T.repository==="TrillionniumFoundation/HeptaTorch" &&
      T.ref==="refs/heads/hia/continuation-20261215" &&
      Number.isSafeInteger(T.run_id) && T.run_id>0 &&
      Number.isSafeInteger(T.job_id) && T.job_id>0 &&
      T.run_attempt===1 && /^[0-9a-f]{40}$/.test(T.head_sha) &&
      T.workflow_path===".github/workflows/hia-main4396-observing-source-two-cold.yml" &&
      T.job_name==="main4396-source-cold" &&
      typeof T.workflow_name==="string" && T.workflow_name.length>0 &&
      typeof T.capture_prefix==="string", "future real ten-field exact target");
    pin(B.registered_target); pin(B.reader_input);
    need(B.registered_target.path.endsWith("/registered-target.json"),"registered target path");
    const base=B.registered_target.path.slice(0,-"registered-target.json".length);
    need(base.endsWith("/actual-run"+T.run_id+"-job"+T.job_id+"/") &&
      T.capture_prefix===base+"capture/"+T.head_sha+"/"+T.job_id+"/" &&
      B.reader_input.path===base+"input-pending-capture.json" &&
      bindingPin.path===base+"preservation-input.json" &&
      B.preservation_prefix===base+"root-original-readback-v1/",
      "one actual base, exact capture storage and complete original preservation root");
    pin(capturePin);
    need(capturePin.path===T.capture_prefix+"capture.json",
      "exact root-supplied capture locator before any capture read");
    const spec={run:T.run_id,job:T.job_id,head:T.head_sha,
      workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix};
    need(same(B.capture_spec,spec) &&
      same(B.once,{"maximum_entry_calls":1,"root_owns_durable_reservation":true,"on_throw_or_unknown_return":"CLOSED_NO_RETRY","local_guard_is_not_persistent":true,"scope":"SEPARATELY_AUTHORIZED_SAVED_CAPTURE_PRODUCTION_CONSUMER","original_capture_only_contract":{"path":"continuation/main64_scalar_identity_reuse_cold_v1/actual-run52004996885-job160793790061/root-capture-only-source-v1/CALLER-STATE-CONTRACT.json","blob_sha":"13e553e2907d6ddac4e0b8566451588dd48b0bd5","bytes":7851,"sha256":"a974c05d45f23c4e04b5b6c12fb5ba1e1a67c05331d09dab095dce7d390257d4"},"original_combined_entry_calls":0,"original_combined_saver_calls":0,"capture_publication_and_closed_capture_only_required_before_consume":true,"separate_saved_consumer_publication_peer_release_and_durable_once_required":true}) &&
      B.require_completed_run_and_job===true &&
      B.qualification_granted===false,"one invocation and no qualification authorization");
    const codecRaw=await whole(IO,FIXED.strict_integer_codec);
    const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
    const exactB=safe(codec,bindingRaw,"preservation input");
    need(same(exactB,B),"whole preservation metadata parses exactly");
    const originalTemplate=safe(codec,await whole(IO,FIXED.reader_input_template),"original reader template");
    const I=safe(codec,await whole(IO,B.reader_input),"new reader input");
    const R=safe(codec,await whole(IO,B.registered_target),"registered target");
    need(same(Object.keys(I).sort(),Object.keys(originalTemplate).sort()),
      "complete original reader input schema without hidden extra fields");
    for (const key of Object.keys(originalTemplate))
      if (!INPUT_CHANGES.includes(key))
        need(same(I[key],originalTemplate[key]),"unchanged whole reader field "+key);
    need(I.binding_complete===true && I.capture===null && I.actual_execution_claimed===false &&
      same(I.reader,FIXED.reader) && same(I.target,T) &&
      same(I.registered_target,B.registered_target) && same(I.capture_spec,spec) &&
      same(R.target,T) && same(R.spec,spec),
      "genuine registry target and spec, not any historical target substitution");
    need(I.activation_binding && typeof I.activation_binding==="object" &&
      same(I.activation_binding.registered_target,B.registered_target) &&
      I.activation_binding.capture_and_reader_root_exclusive===true &&
      I.activation_binding.on_failure_or_lost_return==="CLOSED_NO_RETRY",
      "explicit future root activation binding and closed invocation boundary");
    need(same(I.workflow,originalTemplate.workflow) &&
      I.roles_contract.roles===538 && I.roles_contract.original_roles===536 &&
      I.roles_contract.optional_diagnostic_roles===2 &&
      I.roles_contract.priorities===209 && I.roles_contract.required_whole===25 &&
      I.phases.length===16 && I.batch.stage_order.length===9 && I.batch.seconds_each===600 &&
      I.build_scope.units===64 && I.build_scope.tool_processes_per_build===65 &&
      I.report_limits.shared_emitted_console_bytes===2097152 &&
      I.report_limits.output_tree_bytes===1073741824,
      "fixed diagnostic workflow and all original execution/source/transport boundaries");
    const cap=safe(codec,await whole(IO,capturePin),"capture");
    need(cap.schema==="heptatorch.actual-completed-job.capture.v1" &&
      cap.run===T.run_id && cap.job===T.job_id && cap.head===T.head_sha &&
      cap.run_attempt===T.run_attempt && cap.workflow_path===T.workflow_path &&
      cap.job_name===T.job_name && cap.prefix===T.capture_prefix &&
      cap.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION" &&
      cap.qualification_claimed===false && cap.log_GET_count===1 && cap.maximum_log_GETs===1 &&
      cap.observed_run_status==="completed" && cap.intent &&
      cap.intent.path===T.capture_prefix+"capture-intent.json",
      "sole complete original capture with actual original conclusion fields");
    const intent=safe(codec,await whole(IO,cap.intent),"original one-GET intent");
    need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1" &&
      intent.repository===T.repository && Object.keys(spec).every(key=>intent[key]===spec[key]) &&
      intent.maximum_log_GETs===1 && intent.qualification_claimed===false &&
      intent.interrupted_after_intent_requires_transport_stop_without_retry===true,
      "whole original transport intent, never a newly synthesized acquisition");
    const run=intent.run_metadata,job=intent.job_metadata;
    need(run && job && run.id===T.run_id && run.head_sha===T.head_sha &&
      run.run_attempt===T.run_attempt && run.path===T.workflow_path &&
      run.head_branch==="hia/continuation-20261215" && run.event==="push" &&
      job.id===T.job_id && job.run_id===T.run_id && job.head_sha===T.head_sha &&
      job.run_attempt===T.run_attempt && job.name===T.job_name &&
      run.status==="completed" && job.status==="completed" &&
      cap.original_run_conclusion===run.conclusion &&
      cap.original_job_conclusion===job.conclusion &&
      Array.isArray(job.steps) &&
      same(cap.original_failure_steps,job.steps.filter(row=>row.conclusion==="failure")),
      "both complete original metadata records; failure conclusions are preserved");
    const readerRaw=await whole(IO,FIXED.reader);
    const saverRaw=await whole(IO,FIXED.saver);
    const reader=Function(readerRaw+";return createMainThreadMain4403Readback;")()(H);
    const save=Function(saverRaw)();
    // This is the only reader.read. Both original carrier formats and all
    // 536 original gates / two optional diagnostic roles remain inside the fixed reader.
    const result=await reader.read(IO,B.reader_input,capturePin);
    need(result && result.finding &&
      result.finding.schema==="heptatorch.fixed-main4403-main-thread-capture-readback.finding.v1" &&
      same(result.finding.target,T) && same(result.finding.capture,capturePin) &&
      Array.isArray(result.finding.roles) && result.finding.roles.length===538 &&
      new Set(result.finding.roles.map(row=>row.role)).size===538 &&
      OPTIONAL_ROLES.every(role=>result.finding.roles.some(row=>row.role===role)),
      "original complete finding and exact role domain");
    // The unchanged 77f saver calls getWhole exactly once for each verified
    // role, including empty/binary/footerless JSONL bodies, and the common
    // getter once. It never calls getJSON or reparses an original for saving.
    // Every physical part/index pin is immediately awaited in onSeal.
    const saved=await save(result,IO,H,B.preservation_prefix,journalThenRead);
    const diagnosticOriginals=OPTIONAL_ROLES.map(role=>{
      const original=result.finding.roles.find(row=>row.role===role);
      const persisted=saved.value.roles.find(row=>row.role===role)||null;
      const observation=result.finding.main_thread_diagnostics.find(row=>row.role===role);
      return {role,availability:original.availability,
        original_body_verified:original.original_body_verified,
        original_identity:original.identity,original_preserved:persisted!==null,
        storage: persisted ? {storage_encoding:persisted.storage_encoding,
          carrier_identity:persisted.carrier_identity,parts:persisted.parts} : null,
        diagnostic_status:observation ? observation.status : null,
        missing_or_incomplete_not_reconstructed:true,
        diagnostic_status_changes_SOURCE_qualification:false};
    });
    const receipt={
      schema:"heptatorch.main-thread-diagnostic.read-and-preserve.receipt.v1",
      status:"COMPLETE_AVAILABLE_ORIGINAL_BODIES_SAVED_NO_QUALIFICATION",
      target:T,registered_target:B.registered_target,binding:bindingPin,
      reader:FIXED.reader,reader_input:B.reader_input,saver:FIXED.saver,
      capture:capturePin,capture_intent:cap.intent,
      capture_terminal_storage:cap.terminal.storage,
      original_reader_status:result.finding.status,
      original_run_conclusion:cap.original_run_conclusion,
      original_job_conclusion:cap.original_job_conclusion,
      index:saved.index,original_body_roles:saved.value.original_body_roles,
      diagnostic_originals:diagnosticOriginals,
      calls:{reader_read:1,saver:1,getWhole:"once per original_body_verified role",
        getCompleteColdReport:1,getJSON:0,getMainThreadDiagnostics:0},
      root_owns_persistent_once_control:true,
      lifecycle:"SEPARATELY_AUTHORIZED_SAVED_CAPTURE_PRODUCTION_CONSUMER",
      original_capture_only_contract:FIXED.capture_caller_contract,
      original_capture_only_entry_and_saver_not_called:true,
      old_actual_entry_or_getter_called:false,Actions_or_archive_requested:false,
      raw_originals_not_JSON_reencoded:true,
      finding_is_derived_original_77f_encoding:true,
      no_exact_negative_zero_claim_for_derived_finding:true,
      original_raw_numbers_and_unsafe_integer_lexemes_retained:true,
      original536_SOURCE_gates_unchanged:true,qualification_granted:false};
    const receiptRaw=JSON.stringify(receipt,null,2)+"\n";
    need(H.identity(receiptRaw).bytes<=400000,"small preservation receipt");
    const receiptPath=B.preservation_prefix+"READBACK-SESSION.json";
    const receiptPin=await IO.put(receiptPath,receiptRaw);
    need(receiptPin.path===receiptPath && sameID(receiptPin,H.identity(receiptRaw)),
      "complete preservation receipt identity");
    await journalThenRead({kind:"readback-session",pin:receiptPin,index:saved.index});
    // No original accessors escape: recovery uses already journaled immutable
    // parts, never a second reader/getter/entry after failure or a lost return.
    return {schema:"heptatorch.main-thread-diagnostic.saved-capture-consumption-metadata.v1",
      receipt:receiptPin,index:saved.index,pins:saved.pins.concat([receiptPin]),
      index_parts:saved.index_parts,original_body_roles:saved.value.original_body_roles,
      finding_storage:saved.value.finding,
      complete_cold_report_storage:saved.value.complete_cold_report,
      capture:capturePin,capture_intent:cap.intent,
      original_reader_status:result.finding.status,
      original_run_conclusion:cap.original_run_conclusion,
      original_job_conclusion:cap.original_job_conclusion,
      diagnostic_originals:diagnosticOriginals,
      metadata_only:true,original_raw_and_full_finding_not_returned:true,
      qualification_granted:false,root_must_close_without_retry:true};
  }
  return Object.freeze({readAndPreserve});
}
