"use strict";
return async function readFixedActualMain4403Capture(IO, H, capturePin) {
  const program = {"path":"continuation/actual_main4403_nll_source_cold_readback_v1/read_capture.js","blob_sha":"820acc69368f13a1e9a07bca4396419859fa35b0","bytes":35837,"sha256":"33e4db3b42354b6ae4c9e7b05c0dc7bac0a29ee14c0b1dfee1ecbeb5dc12e016"};
  const input = {"path":"continuation/actual_main4403_nll_source_cold_readback_v1/actual-run51855307413-job160317448211/input-pending-capture.json","blob_sha":"bc63f37965a2dac77569a9ebba8a913ab15d323c","bytes":18107,"sha256":"0fd127056efbacde6da4a6cae5feee4c8eb2d4b7090c49130ff850e14f595774"};
  const target = {"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51855307413,"run_attempt":1,"job_id":160317448211,"head_sha":"843628e7e0737c3454d73ec963f62c5f7c7fc29c","workflow_path":".github/workflows/hia-main4396-observing-source-two-cold.yml","job_name":"main4396-source-cold","capture_prefix":"continuation/actual_main4403_nll_source_cold_readback_v1/actual-run51855307413-job160317448211/capture/843628e7e0737c3454d73ec963f62c5f7c7fc29c/160317448211/","workflow_name":"Exact NLL public API main4403 SOURCE and two64-object cold builds"};
  const registeredPin = {"path":"continuation/actual_main4403_nll_source_cold_readback_v1/actual-run51855307413-job160317448211/registered-target.json","blob_sha":"b2319280982484f090cc8a3a91522597a0ebf85f","bytes":22361,"sha256":"e2e5c7084eb734d8a5995d1aa9391e5682a6b96aa2299e6a949971cc65a86d12"};
  const codecPin = {"blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
  const keys = ["blob_sha", "bytes", "sha256"];
  function need(ok, message) {
    if (!ok) throw Error("fixed-main4403-entry: " + message);
  }
  need(capturePin && typeof capturePin.path === "string" &&
       capturePin.path === target.capture_prefix + "capture.json" &&
       /^[0-9a-f]{40}$/.test(capturePin.blob_sha) &&
       /^[0-9a-f]{64}$/.test(capturePin.sha256) &&
       Number.isSafeInteger(capturePin.bytes) && capturePin.bytes > 0,
       "a new root-supplied immutable completed capture pin is required before any read");
  need(IO && typeof IO.read === "function" && H && typeof H.identity === "function",
       "explicit complete immutable IO and identity helper");
  function same(a,b) {
    if (typeof a !== typeof b) return false;
    if (Object.is(a,b)) return true;
    if (a === null || b === null || typeof a !== "object" ||
        Array.isArray(a) !== Array.isArray(b)) return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length && ak.every((k,n)=>k===bk[n] && same(a[k],b[k]));
  }
  async function whole(pin) {
    const body=await IO.read(pin);
    need(typeof body==="string" &&
      keys.every(key=>H.identity(body)[key]===pin[key]),"complete immutable "+pin.path);
    return body;
  }
  const [raw,inputRaw,registeredRaw,codecRaw]=await Promise.all([
    whole(program),whole(input),whole(registeredPin),whole(codecPin)
  ]);
  const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
  const parsedInput=codec.parseBody(inputRaw),parsedRegistered=codec.parseBody(registeredRaw);
  need(parsedInput.unsafe_integer_lexemes.length===0 &&
       parsedRegistered.unsafe_integer_lexemes.length===0,
       "fixed numeric metadata has exact safe representation");
  const I=parsedInput.value,R=parsedRegistered.value;
  const registryTarget={...target}; delete registryTarget.workflow_name;
  need(I.schema==="heptatorch.fixed-main4403-capture-readback.input.v1" &&
       I.binding_complete===true && I.capture===null && I.actual_execution_claimed===false &&
       same(I.reader,program) && same(I.target,target) &&
       same(I.registered_target,registeredPin) &&
       same(I.post_capture.strict_integer_codec,codecPin),"complete new bound reader input");
  need(R.schema==="heptatorch.actual-nll4403-source-cold.registered-target.v1" &&
       R.status==="REGISTERED_NEW_REAL_JOB_QUEUED" &&
       same(R.target,registryTarget) && R.capture===null && R.capture_requests===0 &&
       R.actual_reader_invocations===0 && R.maximum_log_GETs===1 &&
       R.requires_new_separately_bound_reader===true &&
       R.previous4400_target_not_rebound===true && R.qualification_promoted===false,
       "original exact registration before capture; not a live queued-status requirement");
  need(same(R.capture_spec,I.capture_spec) &&
       same(R.capture_spec,{run:target.run_id,job:target.job_id,head:target.head_sha,
         workflow_path:target.workflow_path,job_name:target.job_name,prefix:target.capture_prefix}),
       "complete six-field sole new capture specification");
  const E=R.execution,A=I.inspected_interfaces;
  need(same(R.workflow,I.workflow) && same(E.W,I.workflow_input) &&
       same(E.M,A.materializer) && same(E.MI,A.materializer_input) &&
       same(E.Q,A.Q) && same(E.QI,A.Q_input) && same(E.Outer,A.outer) &&
       same(E.PF,A.preflight) && R.activation.commit===target.head_sha &&
       R.source_profile===I.source_profile && R.materializer_profile===I.observing_profile &&
       same(R.source_counts,I.expected_census),
       "every newly activated authority/profile/census is the registered original");
  need(R.counts.roles===536 && R.counts.priorities===209 && R.counts.required_whole===25 &&
       R.counts.phases===16 && R.counts.stages===9 &&
       R.counts.current_checkout===1189 && R.counts.retained_checkout===68 &&
       I.report_limits.per_emitted_original_file_bytes===2097152 &&
       I.report_limits.shared_emitted_console_bytes===2097152,
       "unchanged cold transport and original role/phase boundaries");
  const run=R.run_metadata,job=R.job_metadata;
  need(run.id===target.run_id && run.run_attempt===target.run_attempt &&
       run.head_sha===target.head_sha && run.path===target.workflow_path &&
       run.name===target.workflow_name && run.event==="push" &&
       run.head_branch==="hia/continuation-20261215" &&
       job.id===target.job_id && job.run_id===target.run_id &&
       job.head_sha===target.head_sha && job.run_attempt===target.run_attempt &&
       job.name===target.job_name && job.workflow_name===target.workflow_name &&
       job.head_branch==="hia/continuation-20261215",
       "complete saved run and job metadata match this exact new target");
  const create = Function(raw + ";return createFixedMain4403Readback;")();
  const reader = create(H);
  // The reader verifies the exact new input and run/job/head/attempt.
  // Return the original whole-body accessors as well as the finite finding.
  // This entry contains no Actions, log or artifact acquisition fallback.
  const result=await reader.read(IO,input,capturePin);
  result.finding.registered_target=registeredPin;
  result.finding.registered_capture_spec=I.capture_spec;
  result.finding.actual_entry_binding={
    original_registered_status_is_historical:true,exact_new_target_only:true,
    old_CLOSED_entry_called:false,source_control_8MiB_limit_imported:false
  };
  return result;
}
