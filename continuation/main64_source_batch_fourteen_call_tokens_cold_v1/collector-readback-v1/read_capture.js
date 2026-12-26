function createMainThreadMain4403Readback(H) {
  "use strict";
  const ID_KEYS = ["blob_sha", "bytes", "sha256"];
  const DIAGNOSTIC_JSONL = {"path":"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/collector-readback-v1/read_main_thread_jsonl.js","blob_sha":"fb2018dee4544f9674877cee3257d373f07b5fc5","bytes":15164,"sha256":"a1698ebf9334bc4521c16260ae9334e7701d8e983c10e4135a2d8aefc6ee0986"};
  const MAIN_THREAD_DIAGNOSTIC = {"schema":"heptatorch.main64.own-main-thread-diagnostic-roles.v1","program":{"path":"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/diagnostic-v1/sample_main_thread.py","blob_sha":"5e5d13ea050dccf30ccea01881a92e0cda346539","bytes":21936,"sha256":"8b309989dfab60eb0984027045edede782c6757666e259df4c77cecb2fc9d876"},"input":{"path":"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/diagnostic-v1/input.json","blob_sha":"03fcbad0ec098ba752c36aa57ceaee11b2db55c4","bytes":3396,"sha256":"1784ca912fd9ef74d1d4b23901176483aa00a84c2e864ed78e9809e94c418cb7"},"original_batch":{"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/source-cascade-v1/batch_source.py","blob_sha":"fcbbd0dafd3e8e13e2fa277fbd37e023c287ca00","bytes":61928,"sha256":"731d6cbd95bb24bfc8b21c483feec5cdb9d80a25747692ac4184b2e824283348"},"original_input":{"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/source-cascade-v1/input.json","blob_sha":"b411da06d7c9c5d48a8e56fa7091c4e969a63c69","bytes":343059,"sha256":"b9f2bd4e2daf630ba8cc6f113bfca0e000c052334b3871e0db778dad666bb745"},"original_role_count":536,"optional_role_count":2,"role_count":538,"optional_emission_roles":[{"path":"build/processes/source-batch/main-thread-samples.jsonl","role":"build-source-batch-main-thread-samples-jsonl"},{"path":"build/processes/source-batch-read/main-thread-samples.jsonl","role":"build-source-batch-read-main-thread-samples-jsonl"}],"optional_priority_roles":["build-source-batch-main-thread-samples-jsonl","build-source-batch-read-main-thread-samples-jsonl"],"original_priority_role_count":209,"required_success_whole_role_count":25,"priority_policy":"after_all_original209_priority_roles","each_sidecar_maximum_bytes":65536,"sidecar_mode":384,"sidecar_nlink":1,"original_root_tree_includes_sidecars":true,"original_file_limit_bytes":67108864,"original_root_tree_limit_bytes":1073741824,"original_console_limit_bytes":2097152,"wrapper_and_sampler_inside_original_phase_seconds":600,"qualification_from_diagnostics":false,"incomplete_diagnostics_change_SOURCE_result":false,"body_availability":"WHOLE_UTF8 / INDEX_ONLY / MISSING / NOT_EMITTED remain distinct","missing_partial_late_or_footerless_status":"INCOMPLETE","original_underlying_stdout_and_stderr_unchanged":true};
  const ARCHIVE_COLLECTOR_CONTRACT = {"path":"continuation/main64_recovery_archive_provider_v1/collector-readback-v1/archive-collector-contract.json","blob_sha":"75db3568d65270b3fd1dea141b11f2d602b0bf95","bytes":176320,"sha256":"b8ac5a72d21d0f0a39e3ac8a28087f2791143d72e2be5979f08def870d26cc24"};
  function need(ok, message) { if (!ok) throw Error("main4403-readback: " + message); }
  function id(pin) {
    need(pin && /^[0-9a-f]{40}$/.test(pin.blob_sha) &&
      /^[0-9a-f]{64}$/.test(pin.sha256) && Number.isSafeInteger(pin.bytes) &&
      pin.bytes >= 0, "complete immutable three-identity pin");
    return Object.fromEntries(ID_KEYS.map(k => [k, pin[k]]));
  }
  function sameID(a, b) { return !!a && !!b && ID_KEYS.every(k => a[k] === b[k]); }
  function same(a, b) {
    if (a === b) return true;
    if (!a || !b || typeof a !== "object" || typeof b !== "object" ||
        Array.isArray(a) !== Array.isArray(b)) return false;
    const ak = Object.keys(a).sort(), bk = Object.keys(b).sort();
    return sameArray(ak, bk) && ak.every(k => same(a[k], b[k]));
  }
  function sameArray(a, b) { return a.length === b.length && a.every((v, i) => v === b[i]); }
  function at(value, path) { for (const k of path) { if (value == null) return undefined; value = value[k]; } return value; }
  function pick(value, keys) {
    return Object.fromEntries(keys.filter(k => value && Object.prototype.hasOwnProperty.call(value, k)).map(k => [k, value[k]]));
  }
  function ascii(raw) {
    const out = [];
    for (let i = 0; i < raw.length; i += 8192) {
      const block = raw.subarray(i, i + 8192);
      need(block.every(x => x < 128), "original common report is P.encode ASCII JSON");
      out.push(String.fromCharCode(...block));
    }
    return out.join("");
  }
  async function whole(IO, pin, inventory) {
    id(pin);
    const raw = await IO.read(pin);
    need(typeof raw === "string" && sameID(H.identity(raw), pin), "whole immutable UTF8 input identity");
    inventory.set((pin.path || "") + ":" + pin.blob_sha, {path: pin.path || null, ...id(pin)});
    return raw;
  }
  function deTimestamp(line) {
    return line.replace(/\x1b\[[0-9;]*m/g, "").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /, "");
  }
  function packets(terminal, W, codec) {
    const allowed = new Set(W.emission_roles.map(r => r.role));
    const order = W.emission_roles.map(r => r.role), groups = [], byRole = new Map();
    let current = null, wireBytes = 0, packetCount = 0;
    for (const original of terminal.split("\n")) {
      const line = deTimestamp(original);
      const match = /^(OWNED_LEAF)-(COMPLETE|PART|INDEX_ONLY|MISSING) (.*)$/.exec(line);
      if (!match) continue;
      wireBytes += H.utf8(line + "\n").length; packetCount++;
      need(wireBytes <= W.console_bytes, "same original shared two-MiB packet budget");
      const decoded = codec.parseBody(match[3]), v = decoded.value, kind = match[2];
      need(v && typeof v.role === "string" && allowed.has(v.role), "fixed current workflow role");
      if (kind === "PART") {
        need(current && current.kind === "COMPLETE" && current.role === v.role &&
          v.index === current.parts_seen && current.parts_seen < current.header.parts,
          "ordered parts of the current complete role");
        need(decoded.unsafe_integer_lexemes.length === 0, "safe wire-part integer fields");
        current.parts_seen++; current.lines.push(line);
        continue;
      }
      need(!current || current.kind !== "COMPLETE" || current.parts_seen === current.header.parts,
        "previous whole payload finishes before the next role");
      need(!byRole.has(v.role) && v.role === order[groups.length], "unique exact role prefix order");
      if (kind === "COMPLETE") {
        id(v.identity);
        need(v.identity.bytes <= W.console_bytes && Number.isSafeInteger(v.parts) &&
          v.parts >= 1 && v.parts <= 8192, "bounded original complete role");
        need(decoded.unsafe_integer_lexemes.length === 0, "safe complete-header integer fields");
      } else if (kind === "INDEX_ONLY") {
        id(v.fact && v.fact.identity);
      }
      current = {role: v.role, kind, header: v, parts_seen: 0, lines: [line],
        unsafe_integer_lexemes: decoded.unsafe_integer_lexemes};
      groups.push(current); byRole.set(v.role, current);
    }
    const eligible = groups.filter(g => g.kind !== "COMPLETE" || g.parts_seen === g.header.parts);
    return {groups, byRole, wireBytes, packetCount,
      complete_decoder_input: eligible.flatMap(g => g.lines).join("\n") + "\n"};
  }
  function normalSavedStop(v) {
    const rows = v && v.tracked_processes;
    return !!v && v.started === true && Number.isSafeInteger(v.pid) && v.pid > 0 &&
      Number.isSafeInteger(v.exit_code) && (v.exit_code === 0 || v.exit_code === 1) &&
      v.stdout_EOF === true && v.stderr_EOF === true && v.forced_cleanup === false &&
      v.stderr_mirrored === false && !v.timed_out && !v.execution_error &&
      Array.isArray(v.cleanup_errors) && v.cleanup_errors.length === 0 &&
      Array.isArray(v.terminated_process_groups) && v.terminated_process_groups.length === 0 &&
      Array.isArray(v.running_descendants_after_cleanup) && v.running_descendants_after_cleanup.length === 0 &&
      v.termination_method === "exact-PID-starttime-and-pidfd-signals" &&
      Array.isArray(rows) && new Set(rows.map(r => r.pid)).size === rows.length &&
      rows.some(r => r.pid === v.pid && Number.isSafeInteger(r.start_ticks));
  }
  async function read(IO, inputPin, capturePin) {
    // The queued job has no terminal. A later, explicit immutable capture pin is mandatory.
    id(capturePin);
    need(typeof capturePin.path === "string" && capturePin.path.endsWith("/capture.json"),
      "root-supplied exact capture locator required; no Actions/log/artifact API fallback");
    const inventory = new Map();
    const inputRaw = await whole(IO, inputPin, inventory), I = JSON.parse(inputRaw);
    need(I.schema === "heptatorch.fixed-main4403-main-thread-capture-readback.input.v1" &&
      I.capture === null && I.actual_execution_claimed === false &&
      I.binding_complete === true && I.target &&
      Number.isSafeInteger(I.target.run_id) && I.target.run_id > 0 &&
      Number.isSafeInteger(I.target.job_id) && I.target.job_id > 0 &&
      Number.isSafeInteger(I.target.run_attempt) && I.target.run_attempt > 0 &&
      /^[0-9a-f]{40}$/.test(I.target.head_sha) &&
      I.source_profile === "main64-nll-public-api-source-v1" &&
      I.observing_profile === "main64-nll-public-api-observing-source-v1" &&
      same(I.expected_census, {functions: 4403, blocks: 44563,
        instructions: 207897, units: 64, external_calls: 24137}),
      "final fixed4403 execution metadata required; preparation plans cannot read captures");
    const Wraw = await whole(IO, I.workflow_input, inventory), W = JSON.parse(Wraw);
    need(W.schema === "heptatorch.main64-own-main-thread-diagnostic-two-cold.workflow-input.v1" &&
      W.role_count === 538 && W.emission_roles.length === 538 &&
      same(W.main_thread_diagnostic, MAIN_THREAD_DIAGNOSTIC) &&
      same(I.main_thread_diagnostic, MAIN_THREAD_DIAGNOSTIC) &&
      same(I.diagnostic_jsonl_decoder, DIAGNOSTIC_JSONL) &&
      W.priority_roles.length === 209 && W.required_success_whole_roles.length === 25 &&
      W.console_bytes === 2097152 && same(W.build_scope, I.build_scope) &&
      same(W.budget, I.budget) && same(W.post_capture, I.post_capture),
      "whole exact current W, census, protocols and original budgets");
    const archiveContractRaw = await whole(IO, ARCHIVE_COLLECTOR_CONTRACT, inventory);
    const archiveContract = JSON.parse(archiveContractRaw), AC = archiveContract.workflow_field;
    need(same(I.archive_recovery_contract, ARCHIVE_COLLECTOR_CONTRACT) &&
      archiveContract.schema === "heptatorch.retained-r46.archive-collector-source-succession.v1" &&
      same(I.archive_recovery, AC) && same(W.archive_recovery, AC) &&
      archiveContract.after.emission_roles.length === 536 &&
      same(W.emission_roles, archiveContract.after.emission_roles.concat(
        MAIN_THREAD_DIAGNOSTIC.optional_emission_roles)) &&
      same(W.priority_roles, archiveContract.after.priority_roles) &&
      same(W.required_success_whole_roles, archiveContract.after.required_success_whole_roles) &&
      W.files.some(row => same(row, ARCHIVE_COLLECTOR_CONTRACT)),
      "complete explicit archive role/domain contract, never a relabelled5771 physical table");
    const archiveInputs = {};
    for (const [name, pin] of Object.entries(AC.authorities)) {
      need(W.files.some(row => same(row, pin)), "whole fixed archive authority in W runtime: " + name);
      const body = await whole(IO, pin, inventory);
      if (name.endsWith("_input")) archiveInputs[name] = JSON.parse(body);
    }
    need(same(archiveInputs.selected_worker_input.program, AC.authorities.selected_worker_program) &&
      same(archiveInputs.selected_worker_input.custody_program, AC.authorities.archive_custody_program) &&
      same(archiveInputs.selected_worker_input.custody_input, AC.authorities.archive_custody_input) &&
      same(archiveInputs.archive_custody_input.program, AC.authorities.archive_custody_program) &&
      same(archiveInputs.provider_input.program, AC.authorities.provider_program) &&
      same(archiveInputs.provider_input.driver, AC.authorities.driver_program),
      "actual worker/custody/provider source authorities agree without executing them");
    const interfaces = I.inspected_interfaces;
    need(interfaces && same(W.programs.workflow, interfaces.outer) &&
      same(W.programs.cold, interfaces.Q) && same(W.inputs.cold, interfaces.Q_input) &&
      same(W.programs.preflight, interfaces.preflight) &&
      W.profile === I.source_profile && W.job === I.target.job_name &&
      I.workflow.path === I.target.workflow_path &&
      I.target.repository === "TrillionniumFoundation/HeptaTorch" &&
      I.target.ref === "refs/heads/hia/continuation-20261215",
      "actual current W/Outer/Q/QI/PF and exact fixed job domain");
    const QI = JSON.parse(await whole(IO, interfaces.Q_input, inventory));
    const outerRaw = await whole(IO, interfaces.outer, inventory);
    const qRaw = await whole(IO, interfaces.Q, inventory);
    await whole(IO, interfaces.preflight, inventory);
    await whole(IO, I.workflow, inventory);
    need(same(QI.program, interfaces.Q) && same(QI.budget, W.budget) &&
      same(QI.build_scope, W.build_scope) && same(QI.limits, I.original14_limits) &&
      QI.profile === I.source_profile &&
      same(QI.materializer, interfaces.materializer) &&
      same(QI.materializer_input, interfaces.materializer_input) &&
      same(QI.source_batch_program, I.batch.program) &&
      same(QI.source_batch_input, I.batch.input) &&
      same(interfaces.batch, I.batch.program) &&
      same(QI.source_batch_diagnostic_program, MAIN_THREAD_DIAGNOSTIC.program) &&
      same(QI.source_batch_diagnostic_input, MAIN_THREAD_DIAGNOSTIC.input),
      "whole actual QI binds current materializer/Batch and all unchanged budgets/limits");
    const authority = I.source_authorities;
    need(authority && same(QI.final_source_program, authority.program) &&
      same(QI.final_source_input, authority.input) &&
      same(QI.final_source_derivation, authority.derivation) &&
      same(QI.final_source_ready, authority.ready) &&
      same(authority.program, I.source_program) &&
      same(W.source_provider, authority.ready),
      "complete explicit current final SOURCE authority roles");
    const FI = JSON.parse(await whole(IO, authority.input, inventory));
    const BI = JSON.parse(await whole(IO, I.batch.input, inventory));
    const mRaw = await whole(IO, interfaces.materializer, inventory);
    need(FI.profile === I.source_profile && same(FI.program, authority.program) &&
      same(FI.source_counts, I.expected_census) &&
      same(FI.source_runtime, W.build_scope.runtime) &&
      same(I.source_runtime, FI.source_runtime) &&
      same(FI.original14_limits, I.original14_limits) &&
      same(BI.program, I.batch.program) && Array.isArray(BI.stage_rows) &&
      BI.stage_rows.length === 9 &&
      sameArray(BI.stage_rows.map(row => row.name), I.batch.stage_order) &&
      same(BI.stage_rows[8].program, authority.program) &&
      same(BI.stage_rows[8].input, authority.input) &&
      BI.stage_rows[8].profile === I.source_profile,
      "whole current source metadata and real ninth stage; no old4400 or old4397 substitution");
    need(outerRaw.includes('and admission["profile"] == "' + I.observing_profile + '"') &&
      qRaw.includes('and admission["profile"] == "' + I.observing_profile + '"') &&
      mRaw.includes('PROFILE = "' + I.observing_profile + '"'),
      "fixed current materializer profile gates agree in actual complete code");
    for (const pin of [interfaces.Q, interfaces.Q_input, interfaces.outer,
      interfaces.preflight, interfaces.materializer, interfaces.materializer_input,
      I.batch.program, I.batch.input, authority.program, authority.input,
      authority.derivation, authority.ready])
      need(W.files.some(row => same(row, pin)), "each actual authority is in complete W runtime roster");
    for (const pin of [MAIN_THREAD_DIAGNOSTIC.program, MAIN_THREAD_DIAGNOSTIC.input])
      need(W.files.some(row => same(row, pin)) && QI.files.some(row => same(row, pin)),
        "both fixed diagnostic authorities occur in complete current runtime");
    await whole(IO, MAIN_THREAD_DIAGNOSTIC.program, inventory);
    const diagnosticInput = JSON.parse(await whole(IO, MAIN_THREAD_DIAGNOSTIC.input, inventory));
    need(same(diagnosticInput.program, MAIN_THREAD_DIAGNOSTIC.program) &&
      same(diagnosticInput.original_batch, I.batch.program) &&
      same(diagnosticInput.original_input, I.batch.input) &&
      diagnosticInput.policy.maximum_file_bytes === 65536 &&
      diagnosticInput.policy.supervisor_seconds_unchanged === 600 &&
      same(diagnosticInput.qualification, {diagnostic_only: true,
        SOURCE: false, native: false, numerical: false}),
      "source-only fixed sampler input; no historical Q/W provenance retargeting");
    const jsonRaw = await whole(IO, I.post_capture.strict_integer_codec, inventory);
    const codec = Function(jsonRaw + ";return createStoppedDiagnosticSourceDecoder;")()(H);
    const diagnosticRaw = await whole(IO, DIAGNOSTIC_JSONL, inventory);
    const diagnosticDecoder = Function(diagnosticRaw + ";return createMainThreadDiagnosticJSONL;")()(H, codec);
    const gzipRaw = await whole(IO, I.post_capture.gzip_decoder, inventory);
    const G = Function("return " + gzipRaw)()(H);
    const decoderRaw = await whole(IO, I.post_capture.console_decoder, inventory);
    const D = Function(decoderRaw + ";return decoderFactory;")()(H, G);
    const capRaw = await whole(IO, capturePin, inventory), cap = codec.parseBody(capRaw).value;
    const T = I.target;
    need(cap.schema === "heptatorch.actual-completed-job.capture.v1" &&
      cap.run === T.run_id && cap.job === T.job_id && cap.head === T.head_sha &&
      cap.run_attempt === T.run_attempt && cap.workflow_path === T.workflow_path &&
      cap.job_name === T.job_name &&
      cap.status === "COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION" &&
      cap.qualification_claimed === false && cap.log_GET_count === 1 &&
      cap.maximum_log_GETs === 1 && cap.observed_run_status === "completed",
      "fixed new completed run/job/head/attempt and sole root capture");
    need(typeof T.capture_prefix === "string" &&
      capturePin.path === T.capture_prefix + "capture.json",
      "physical capture path is the exact newly registered locator");
    const terminal = cap.terminal;
    need(terminal && (terminal.storage === "whole-file" ||
      terminal.storage === "complete-UTF8-parts"), "complete original terminal storage");
    id(terminal.identity);
    need(cap.prefix === T.capture_prefix, "terminal carrier uses the exact registered capture prefix");
    const terminalPath = T.capture_prefix + "complete-terminal.txt";
    let terminalRaw;
    if (terminal.storage === "whole-file") {
      id(terminal.pin);
      need(terminal.pin.path === terminalPath &&
        sameID(terminal.pin, terminal.identity) && terminal.identity.bytes <= 550000,
        "original capture whole-file locator, complete identity and original small-storage bound");
      terminalRaw = await whole(IO, terminal.pin, inventory);
    } else {
      need(Array.isArray(terminal.parts) && terminal.parts.length > 0 &&
        terminal.manifest && terminal.manifest.path === terminalPath + ".complete-manifest.json",
        "complete terminal parts and exact manifest locator");
      const manifestRaw = await whole(IO, terminal.manifest, inventory);
      const manifest = codec.parseBody(manifestRaw).value;
      need(manifest.schema === "heptatorch.complete-UTF8-physical-parts.v1" &&
        manifest.logical_path === terminalPath &&
        sameID(manifest.whole_identity, terminal.identity) &&
        same(manifest.parts, terminal.parts) && manifest.whole_forward_join_verified === true &&
        manifest.partial_body_not_substituted === true, "whole terminal manifest and complete ordered list");
      const textParts = [];
      let offset = 0;
      for (let n = 0; n < terminal.parts.length; n++) {
        const row = terminal.parts[n];
        id(row.pin);
        need(row.ordinal === n && row.byte_offset === offset &&
          row.pin.path === terminalPath + ".parts/" + String(n).padStart(4, "0") + ".txt" &&
          row.pin.bytes > 0 && row.pin.bytes <= 400000 &&
          row.pin.bytes <= terminal.identity.bytes - offset,
          "exact terminal part path, order, byte offsets and original part boundary");
        const raw = await whole(IO, row.pin, inventory);
        textParts.push(raw); offset += row.pin.bytes;
      }
      terminalRaw = textParts.join("");
      need(offset === terminal.identity.bytes, "complete terminal part byte sum");
    }
    need(sameID(H.identity(terminalRaw), terminal.identity),
      "complete new terminal all three identities");
    const transport = packets(terminalRaw, W, codec);
    const decoded = D.decode(transport.complete_decoder_input, "OWNED_LEAF");
    const rawRows = new Map(decoded.rows.map(r => [r.role, r]));
    const binaryRows = new Map(decoded.binary.map(r => [r.role, r]));
    const roleFacts = W.emission_roles.map(expected => {
      const g = transport.byRole.get(expected.role), r = rawRows.get(expected.role) || binaryRows.get(expected.role);
      let availability = "NOT_EMITTED";
      if (g) availability = g.kind === "COMPLETE" ?
        (r ? (rawRows.has(expected.role) ? "WHOLE_UTF8" : "WHOLE_BINARY") : "INCOMPLETE_TRANSPORT") : g.kind;
      return {role: expected.role, path: expected.path, availability,
        identity: r ? r.identity : g && g.kind === "INDEX_ONLY" ? g.header.fact.identity : null,
        parts_received: g && g.kind === "COMPLETE" ? g.parts_seen : null,
        declared_parts: g && g.kind === "COMPLETE" ? g.header.parts : null,
        original_body_verified: !!r, identity_does_not_assert_published_blob_exists: true, wire_encoding: r ? r.wire_encoding || "raw" : null,
        encoded_identity: r && r.encoded_identity || null,
        physical_fact: g && g.kind === "INDEX_ONLY" ? g.header.fact : null,
        physical_integer_lexemes: g && g.kind === "INDEX_ONLY" ? g.unsafe_integer_lexemes : [],
        absence_is_not_proof_of_unreached_execution: !r};
    });
    const roleMap = new Map(roleFacts.map(r => [r.role, r]));
    const parsed = new Map(), parseFailures = [];
    function json(role, optional = true) {
      if (parsed.has(role)) return parsed.get(role);
      const r = rawRows.get(role);
      if (!r) { if (!optional) need(false, "required whole UTF8 body " + role); return null; }
      try { const v = codec.parseBody(r.raw); parsed.set(role, v); return v; }
      catch (error) { parseFailures.push({role, identity: r.identity, message: String(error.message || error)});
        if (!optional) throw error; return null; }
    }
    for (const row of W.emission_roles)
      if (row.path.endsWith(".json") && rawRows.has(row.role)) json(row.role, false);
    const current = json("current-job-json");
    const context = current && current.value;
    const contextMatch = context ? context.GITHUB_ACTIONS === "true" &&
      context.GITHUB_REPOSITORY === T.repository && context.GITHUB_RUN_ID === String(T.run_id) &&
      context.GITHUB_RUN_ATTEMPT === String(T.run_attempt) && context.GITHUB_JOB === T.job_name &&
      context.GITHUB_SHA === T.head_sha && context.GITHUB_REF === T.ref &&
      context.GITHUB_WORKFLOW === T.workflow_name && context.RUNNER_OS === "Linux" &&
      sameArray(Object.keys(context).sort(), W.actual_context.fields.slice().sort()) &&
      typeof context.GITHUB_WORKSPACE === "string" : null;
    const worker = json("cold-worker-failure"), batchFailure = json("source-cascade-source-failure");
    function runner(role, seconds) {
      const r = json(role); if (!r) return {role, availability: roleMap.get(role).availability, body_verified: false};
      const v = r.value, base = role.replace(/-json$/, "");
      const streams = ["stdout", "stderr"].map(name => {
        const s = rawRows.get(base + "-" + name) || binaryRows.get(base + "-" + name);
        const fact = roleMap.get(base + "-" + name);
        return {name, role: base + "-" + name, availability: fact ? fact.availability : "NOT_DECLARED",
          body_verified: !!s, identity: s ? s.identity : fact && fact.identity,
          whole_identity_agrees_with_receipt: s ?
            s.identity.bytes === v[name + "_bytes"] && s.identity.sha256 === v[name + "_sha256"] : null};
      });
      return {role, availability: "WHOLE_UTF8", identity: rawRows.get(role).identity,
        body_verified: true, expected_timeout_seconds: seconds,
        exact_timeout_in_saved_receipt: v.timeout_seconds === seconds,
        receipt: pick(v, ["argv", "cwd", "environment", "started", "pid", "exit_code", "timeout_seconds",
          "timed_out", "execution_error", "stdout_bytes", "stdout_sha256", "stderr_bytes", "stderr_sha256",
          "stdout_EOF", "stderr_EOF", "forced_cleanup", "stderr_mirrored", "cleanup_errors",
          "terminated_process_groups", "running_descendants_after_cleanup", "termination_method",
          "tracked_processes"]), streams,
        saved_normal_stop_fields: normalSavedStop(v),
        actual_live_process_table_not_rechecked: true};
    }
    const phaseRows = I.phases.map(row => {
      const observation = runner("build-" + row.label + "-runner-json", row.seconds);
      let recordedOrder = null;
      if (worker && worker.value.phase && observation.availability === "MISSING") {
        const f = worker.value.phase === "observing-source-admission" ? 13.5 :
          I.phases.findIndex(p => p.label === worker.value.phase);
        if (f >= 0 && I.phases.findIndex(p => p.label === row.label) > f)
          recordedOrder = "LATER_THAN_WHOLE_FAILURE_PHASE_IN_FIXED_SERIAL_RUN";
      }
      return {label: row.label, seconds: row.seconds, observation,
        failure_order_only: recordedOrder, absence_alone_proves_no_execution: false};
    });
    function batchStdout(mode) {
      const role = "build-source-batch" + (mode === "read" ? "-read" : "") + "-runner-stdout";
      const r = json(role); if (!r) return {role, availability: roleMap.get(role).availability};
      const v = r.value, phase = phaseRows.find(p => p.label === "source-batch" + (mode === "read" ? "-read" : ""));
      const expectedStatus = mode === "read" ? "PASS_COMPLETE_STOPPED_NINE_SOURCE_STAGES" :
        "PASS_SAVED_NINE_SOURCE_STAGES_REQUIRING_INDEPENDENT_BATCH_READ";
      const expectedIndependent = mode === "read";
      let exactArgv = null;
      if (contextMatch && phase.observation.receipt) {
        const repo = context.GITHUB_WORKSPACE + "/.main4396-source-cold-current";
        const output = context.GITHUB_WORKSPACE + "/main4396-source-cold-" + T.run_id + "-" + T.run_attempt + "/build";
        const actual = phase.observation.receipt.argv;
        const tail = ["-I", "-S", "-B", repo + "/" + MAIN_THREAD_DIAGNOSTIC.program.path,
          "--diagnostic-input", repo + "/" + MAIN_THREAD_DIAGNOSTIC.input.path,
          "--diagnostic-input-sha256", MAIN_THREAD_DIAGNOSTIC.input.sha256, "--",
          repo + "/" + I.batch.program.path,
          "--repository", repo, "--input", repo + "/" + I.batch.input.path,
          "--input-sha256", I.batch.input.sha256, "--scope", output,
          "--output", output + "/source-cascade", "--mode", mode];
        exactArgv = Array.isArray(actual) && typeof actual[0] === "string" &&
          actual[0].endsWith("/python3.12") && sameArray(actual.slice(1), tail);
      }
      return {role, identity: rawRows.get(role).identity,
        value: pick(v, ["status", "profile", "report", "independent_batch_report_recomputed",
          "unit_parse_reuse", "native_executed", "numerical_qualification"]),
        expected_status: expectedStatus,
        status_and_independent_domain_agree: v.status === expectedStatus &&
          v.independent_batch_report_recomputed === expectedIndependent,
        exact_new_batch_argv: exactArgv,
        normal_zero_exit_receipt_visible: phase.observation.saved_normal_stop_fields === true &&
          phase.observation.receipt.exit_code === 0 && phase.observation.receipt.stderr_bytes === 0,
        cache_hit_counts_not_reported_or_inferred: true};
    }
    const stageReports = I.batch.stage_order.map(name => {
      const role = name + "-complete-source-report", r = json(role);
      const stageAuthority = BI.stage_rows.find(row => row.name === name);
      return {name, role, availability: roleMap.get(role).availability,
        expected_source_profile: stageAuthority.profile,
        whole_saved_profile_matches_fixed_stage: r ? r.value.profile === stageAuthority.profile : null,
        identity: roleMap.get(role).identity,
        complete_saved_report_observed: !!r,
        report: r ? pick(r.value, ["schema", "status", "profile", "source82_count", "client14_count",
          "source_runtime", "cold_build_executed", "native_executed", "Torch_executed",
          "numerical_qualification", "compatibility_qualification", "qualification_transferred"]) : null,
        independent_read_not_inferred_from_saved_REPORT_alone: true};
    });
    let common = null, commonSource = null;
    const direct = rawRows.get("complete-cold-report"), encoding = json("complete-cold-report-encoding-json");
    const carrier = binaryRows.get("complete-cold-report-json-gz") || rawRows.get("complete-cold-report-json-gz");
    if (direct) { common = {identity: direct.identity, raw: direct.raw, ...json("complete-cold-report", false)};
      commonSource = "WHOLE_DIRECT_ROLE"; }
    if (carrier && encoding) {
      const e = encoding.value; id(e.original); id(e.compressed);
      need(e.schema === "heptatorch.main4396-complete-report-encoding.v1" &&
        e.complete_decompressed_body_equal === true && e.original_file_retained === true &&
        e.partial_payload_is_not_complete === true &&
        e.original.bytes <= 64 * 1024 * 1024 && sameID(e.compressed, carrier.identity),
        "complete common-report encoding and both identities");
      const compressed = carrier.raw !== undefined ? H.utf8(carrier.raw) : G.decodeBase64(carrier.base64);
      const bytes = G.decodeGzip(compressed, id(e.original)), raw = ascii(bytes);
      need(sameID(H.identity(raw), e.original), "whole original common-report ASCII bytes");
      if (common) need(raw === common.raw, "direct and lossless common report exactly equal");
      const indexed = roleMap.get("complete-cold-report").identity;
      if (indexed) need(sameID(indexed, e.original), "full expanded original agrees with original role identity");
      common = {identity: id(e.original), raw, ...codec.parseBody(raw)};
      commonSource = direct ? "WHOLE_DIRECT_AND_COMPLETE_GZIP" : "COMPLETE_GZIP_ORIGINAL_RECOVERED";
    }
    function cold(label) {
      const role = label + "-build-json", parsedBuild = json(role);
      if (!parsedBuild) return {label, role, availability: roleMap.get(role).availability,
        whole_build_report_observed: false};
      const v = parsedBuild.value, processes = Array.isArray(v.processes) ? v.processes : [];
      const compilers = processes.filter(p => p.name !== "link"), links = processes.filter(p => p.name === "link");
      const imageRole = roleMap.get(label + "-heptatorch");
      const expectedUnits = W.emission_roles.filter(r => r.role.startsWith(label + "-unit-") && r.role.endsWith("-o"))
        .map(r => r.role.slice((label + "-unit-").length, -2));
      const observedUnits = Array.isArray(v.units) ? v.units.map(u => u.name) : [];
      const image = rawRows.get(label + "-heptatorch") || binaryRows.get(label + "-heptatorch");
      return {label, role, availability: "WHOLE_UTF8", identity: rawRows.get(role).identity,
        whole_build_report_observed: true,
        reported: pick(v, ["schema", "status", "source_sha256", "manifest_sha256", "functions", "blocks",
          "instructions", "units_planned", "complete_core_bodies_matched", "objects_reused",
          "all_inputs_unchanged", "compiler_sha256", "linker_sha256", "link_exit",
          "native_bytes", "native_sha256", "limits", "stack"]),
        compiler_receipts_observed: compilers.length, link_receipts_observed: links.length,
        complete64_manifest_order_in_report: expectedUnits.length === 64 && sameArray(observedUnits, expectedUnits),
        exact65_reported_process_order: sameArray(processes.map(p => p.name), expectedUnits.concat(["link"])),
        compiler_zero_exit_reported: compilers.filter(p => p.started === true && p.exit_code === 0 &&
          p.stdout_EOF === true && p.stderr_EOF === true && !p.timed_out).length,
        processes: processes.map(p => pick(p, ["name", "started", "exit_code", "timed_out", "execution_error",
          "stdout_EOF", "stderr_EOF", "input_bytes", "input_sha256", "stdout_bytes", "stdout_sha256",
          "stderr_bytes", "stderr_sha256"])),
        reported_unit_layouts: Array.isArray(v.units) ? v.units.map(u => pick(u, ["name", "source_sha256",
          "compiler_exit", "compiler_stderr_bytes", "object_bytes", "object_sha256", "object_layout"])) : [],
        image_role: imageRole,
        whole_image_matches_reported_identity: image ? image.identity.bytes === v.native_bytes &&
          image.identity.sha256 === v.native_sha256 : null,
        report_is_not_all64_object_bodies: true,
        source_census_matches_fixed_expected:
          v.functions === I.expected_census.functions && v.blocks === I.expected_census.blocks &&
          v.instructions === I.expected_census.instructions && v.units_planned === I.expected_census.units,
        source_identity_matches_fixed_runtime: v.source_sha256 === I.source_runtime.sha256,
        original14_limits_match: same(v.limits, I.original14_limits)};
    }
    const commonValue = common && common.value;
    const commonSummary = commonValue ? {
      availability: commonSource, identity: common.identity,
      recovered_identity_does_not_assert_published_blob_exists: true,
      unsafe_integer_count: common.unsafe_integer_lexemes.length,
      reported: pick(commonValue, ["schema", "status", "profile", "build_driver_variant", "functions",
        "blocks", "instructions", "units", "tools_per_build", "products_per_build",
        "original_unchanged_objects", "actual_external_relocations_per_build", "all68_products_equal",
        "retained68_complete", "cold_build_executed", "complete_SOURCE_chain",
        "linked_HIA_image_executed", "Torch_executed", "numerical_qualification"]),
      final_counts: at(commonValue, ["source", "final_counts"]) || null,
      original_object_counts: at(commonValue, ["source", "original_object_domain", "counts"]) || null,
      materializer_report_fact: at(commonValue, ["source", "observing_SOURCE_admission", "report", "fact"]) || null,
      independent_batch_read: at(commonValue, ["source", "observing_SOURCE_admission", "report", "value",
        "complete_independent_batch_readback", "independent_batch_report_recomputed"]) ?? null,
      whole_source_files_not_reread_by_this_interface: true,
      source_census_matches_fixed_expected: same(at(commonValue, ["source", "final_counts"]), I.expected_census),
      source_profile_matches_fixed_expected: commonValue.profile === I.source_profile,
      observing_profile_matches_fixed_expected:
        at(commonValue, ["source", "observing_SOURCE_admission", "profile"]) === I.observing_profile,
      original14_limits_match: same(commonValue.all14_limits, I.original14_limits)
    } : {availability: "NO_COMPLETE_COMMON_REPORT", identity: null};
    const reportSizes = roleFacts.filter(r => r.path.endsWith(".json") && r.identity).map(r => ({
      role: r.role, bytes: r.identity.bytes, evidence: r.availability,
      whole_body_observed: r.original_body_verified,
      size_alone_is_not_validation: true
    }));
    const retained = json("failed-tool-retention-json");
    if (retained && Array.isArray(retained.value.observing_SOURCE_evidence))
      for (const e of retained.value.observing_SOURCE_evidence)
        if (e.state === "COMPLETE" && e.identity && typeof e.path === "string" &&
            e.path.endsWith("/SOURCE-ADMISSION.json"))
          reportSizes.push({role: "M-admission-retained-physical-fact", bytes: e.identity.bytes,
            evidence: "IDENTITY_IN_COMPLETE_RETENTION_REPORT",
            effective_first_write_limit: 32 * 1024 * 1024,
            fits_original_first_write_limit: e.identity.bytes <= 32 * 1024 * 1024,
            embedded_complete_value_available: !!e.value, standalone_body_not_inferred: true});
    const mFact = commonSummary.materializer_report_fact;
    if (mFact && mFact.identity) reportSizes.push({role: "embedded-M-admission-fact",
      bytes: mFact.identity.bytes, evidence: "PHYSICAL_FACT_EMBEDDED_IN_COMPLETE_Q_REPORT",
      effective_first_write_limit: 32 * 1024 * 1024,
      fits_original_first_write_limit: mFact.identity.bytes <= 32 * 1024 * 1024,
      original_standalone_body_not_inferred: true});
    const requiredBodiesComplete = W.required_success_whole_roles.every(role =>
      roleMap.get(role).original_body_verified);
    // The original536 predicates exclude the separately optional sidecars.
    // Missing/partial diagnostic records never fail or qualify underlying SOURCE.
    const packetRosterComplete = transport.groups.length >= 536 &&
      transport.groups.slice(0, 536).every(group => group.kind !== "COMPLETE" ||
        group.parts_seen === group.header.parts);
    const allDeclaredBodiesComplete = roleFacts.slice(0, 536).every(row => row.original_body_verified);
    const diagnosticPacketRosterComplete = transport.groups.length === 538 &&
      transport.groups.every(group => group.kind !== "COMPLETE" ||
        group.parts_seen === group.header.parts);
    const mainThreadObservations = MAIN_THREAD_DIAGNOSTIC.optional_emission_roles.map((spec, index) => {
      const phase = index === 0 ? "source-batch" : "source-batch-read";
      const mode = index === 0 ? "run" : "read";
      const fact = roleMap.get(spec.role), body = rawRows.get(spec.role);
      const phaseRow = phaseRows.find(row => row.label === phase);
      const saved = phaseRow && phaseRow.observation.receipt;
      const repository = contextMatch ? context.GITHUB_WORKSPACE + "/" + W.actual_context.current : null;
      const output = contextMatch ? context.GITHUB_WORKSPACE + "/main4396-source-cold-" +
        T.run_id + "-" + T.run_attempt + "/build" : null;
      const originalArgv = repository ? [repository + "/" + I.batch.program.path,
        "--repository", repository, "--input", repository + "/" + I.batch.input.path,
        "--input-sha256", I.batch.input.sha256, "--scope", output,
        "--output", output + "/source-cascade", "--mode", mode] : null;
      const tail = originalArgv ? ["-I", "-S", "-B",
        repository + "/" + MAIN_THREAD_DIAGNOSTIC.program.path,
        "--diagnostic-input", repository + "/" + MAIN_THREAD_DIAGNOSTIC.input.path,
        "--diagnostic-input-sha256", MAIN_THREAD_DIAGNOSTIC.input.sha256, "--", ...originalArgv] : null;
      const exactWrapper = !!tail && !!saved && Array.isArray(saved.argv) &&
        typeof saved.argv[0] === "string" && saved.argv[0].endsWith("/python3.12") &&
        sameArray(saved.argv.slice(1), tail);
      const observation = diagnosticDecoder.inspect(body ? body.raw : null, {
        role: spec.role, path: spec.path, phase, availability: fact.availability,
        identity: body ? body.identity : null,
        diagnostic_input_identity: id(MAIN_THREAD_DIAGNOSTIC.input),
        original_batch: I.batch.program, original_input: I.batch.input,
        original_argv: originalArgv, runner_pid: saved ? saved.pid : null,
        context_verified: contextMatch === true && exactWrapper &&
          Number.isSafeInteger(saved.pid) && saved.pid > 0
      });
      return {...observation, exact_wrapper_argv_observed: exactWrapper,
        runner_role: "build-" + phase + "-runner-json",
        original_runner_body_verified: !!saved,
        original_timeout_observed: saved ? saved.timeout_seconds : null,
        original_phase_seconds_unchanged: 600,
        descriptor_byte_bound_observed: fact.identity ? fact.identity.bytes <= 65536 : null,
        original_availability: fact.availability,
        whole_original_sidecar_available_via_getWhole: !!body,
        sidecar_source_mode_nlink: {mode: "0600", nlink: 1, independently_observed: false},
        artifact_tree_retention_declared_by_fixed_workflow_not_downloaded: true};
    });
    function archiveObservation() {
      const roles = AC.roles, schemas = AC.schemas, statuses = AC.statuses;
      const directory = contextMatch ?
        context.GITHUB_WORKSPACE + "/main4396-source-cold-" + T.run_id + "-" + T.run_attempt + "/build" : null;
      const repository = contextMatch ? context.GITHUB_WORKSPACE + "/" + W.actual_context.current : null;
      const retainedRoot = contextMatch ? context.GITHUB_WORKSPACE + "/" + W.actual_context.retained : null;
      const output = directory && directory + "/recovery/recovered";
      const custodyRoot = output && output + "/original-restore";
      const fields = ["st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
        "st_size", "st_mtime_ns", "st_ctime_ns"];
      function exactInteger(value) {
        if (Number.isSafeInteger(value)) return BigInt(value);
        if (typeof value === "string" && /^-?[0-9]+$/.test(value)) return BigInt(value);
        need(value && sameArray(Object.keys(value), ["__exact_decimal_integer__"]) &&
          typeof value.__exact_decimal_integer__ === "string" &&
          /^-?(?:0|[1-9][0-9]*)$/.test(value.__exact_decimal_integer__),
          "historical integer is preserved as original decimal text or exact codec marker");
        return BigInt(value.__exact_decimal_integer__);
      }
      function physical(value, bytes) {
        need(value && sameArray(Object.keys(value).sort(), fields.slice().sort()),
          "observed current archive fact retains all nine physical fields");
        for (const name of fields)
          need(typeof value[name] === "string" && /^-?(?:0|[1-9][0-9]*)$/.test(value[name]),
            "original current physical decimal strings remain exact: " + name);
        need(BigInt(value.st_size) === BigInt(bytes) && BigInt(value.st_nlink) === 1n &&
          (BigInt(value.st_mode) & 0o170000n) === 0o100000n,
          "reported current regular singleton file and exact byte count");
        return BigInt(value.st_mode) & 0o777n;
      }
      function fact(value, expectedPath, expectedIdentity, custodyFact = false) {
        const keys = ["path", "identity", "physical"].concat(custodyFact ? ["git_blob_locator_available"] : []);
        need(value && sameArray(Object.keys(value).sort(), keys.sort()) &&
          typeof value.path === "string" && value.path.startsWith("/") && !value.path.includes("\0") &&
          (!expectedPath || value.path === expectedPath) &&
          (!custodyFact || value.git_blob_locator_available === false),
          "explicit observed worker/custody fact shape and physical path");
        id(value.identity);
        need(!expectedIdentity || sameID(value.identity, expectedIdentity),
          "whole observed fact matches the independently available identity");
        return physical(value.physical, value.identity.bytes);
      }
      function full(name) { const p = json(roles[name]); return p && p.value; }
      function requireSchema(name, value) {
        if (value) need(value.schema === schemas[name], "explicit new archive report schema: " + name);
      }
      function noClaims(value, names) {
        for (const name of names) need(value[name] === false, "archive report preserves false boundary: " + name);
      }
      function agreesWithBody(name, observedFact, custodyFact = false) {
        const row = rawRows.get(roles[name]);
        fact(observedFact, directory && directory + "/" +
          roleMap.get(roles[name]).path.replace(/^build\//, ""), row && row.identity, custodyFact);
        return !!row;
      }
      const selected = full("selected_report"), summary = full("selected_summary");
      const driver = full("driver_readback"), snapshot = full("current_readback"), custody = full("custody_report");
      for (const [name, value] of Object.entries({
        selected_report: selected, selected_summary: summary, driver_readback: driver,
        current_readback: snapshot, custody_report: custody
      })) requireSchema(name, value);
      const plan = archiveInputs.archive_custody_input.fixed_selected_original;
      need(plan && Object.keys(plan).length === 86 &&
        Object.values(plan).reduce((n, row) => n + row.bytes, 0) === 31367337,
        "fixed selected-original86 metadata, not the final NLL client domain");
      if (custody) {
        need(custody.status === statuses.custody_report && custody.profile === AC.profiles.custody &&
          custody.logical_files === 5771 && custody.logical_bytes === 213102862 &&
          custody.unique_payloads === 2708 && custody.unique_payload_bytes === 136045862 &&
          custody.selected_original_files_count === 86 && custody.selected_original_bytes === 31367337 &&
          custody.archive_only_logical_files === 5685,
          "reported full logical archive and selected-original domain remain distinct");
        for (const name of ["all_archive_payloads_fully_decoded", "all_logical_aliases_hashed_from_actual_payload",
          "complete_original_manifest_raw_preserved", "complete_member_order_and_alias_mapping_retained",
          "selected_original_bytes_modes_and_nine_physical_fields_verified",
          "archive_and_all_custody_outputs_inside_same_counted_root",
          "report_is_fresh_recomputable_custody_evidence_only"])
          need(custody[name] === true, "saved custody predicate is explicitly reported: " + name);
        noClaims(custody, ["future_Q_complete_count_root_gate_executed",
          "original_5771_independent_physical_contract_satisfied", "old_restore_report_status_reused",
          "selected_output86_created_or_verified", "future_selected_output_worker_connected",
          "source_recovery_driver_connected", "Q_provider_connected", "HIA_executed", "native_execution",
          "cold_build_executed", "numerical_qualification", "previous_qualification_transferred",
          "performance_measurement_available"]);
        need(custody.authority && (!directory || custody.authority.count_root === directory) &&
          (!custodyRoot || custody.authority.custody_output === custodyRoot) &&
          same(custody.authority.selected_original_plan, plan),
          "saved custody uses the actual same count root and complete fixed selection");
        fact(custody.archive, custodyRoot && custodyRoot + "/complete-evidence.tar.xz", null, true);
        fact(custody.original_manifest, custodyRoot && custodyRoot + "/ORIGINAL_FILES.json", null, true);
        fact(custody.complete_logical_members, custodyRoot && custodyRoot + "/ARCHIVE_MEMBERS.json", null, true);
        fact(custody.selected_original_files, custodyRoot && custodyRoot + "/SELECTED_ORIGINAL_FILES.json", null, true);
        fact(custody.authority.component_program,
          repository && repository + "/" + AC.authorities.archive_custody_program.path,
          AC.authorities.archive_custody_program, true);
        fact(custody.authority.component_input,
          repository && repository + "/" + AC.authorities.archive_custody_input.path,
          AC.authorities.archive_custody_input, true);
        need(custody.authority.retained_files &&
          sameArray(Object.keys(custody.authority.retained_files).sort(),
            W.retained_files.map(row => row.path).sort()), "all68 retained fact names");
        for (const pin of W.retained_files)
          fact(custody.authority.retained_files[pin.path],
            retainedRoot && retainedRoot + "/" + pin.path, pin, true);
      }
      let selectedRows = null;
      if (selected) {
        need(selected.status === statuses.selected_report && selected.profile === AC.profiles.selected &&
          selected.selected_file_count === 86 && selected.selected_original_file_count === 86 &&
          selected.current_output_file_count === 86 && selected.source70_count === 70 &&
          selected.hardsigmoid_client14_count === 14 && selected.retained_toolchain_count === 2 &&
          (!directory || selected.same_count_root === directory) &&
          selected.all_selected_bytes_and_physical_facts_rechecked === true &&
          selected.selected_original_and_current_outputs_complete === true,
          "selected-original86 and actual current-output86 saved source-only report");
        noClaims(selected, ["actual_original_restore_executed", "old5771_physical_contract_claimed",
          "original_restore_PASS_reused", "actual_HIA_compilation", "actual_HIA_execution",
          "retained_HIA_image_executed", "historical_numerical_qualification_transferred",
          "full_PyTorch_complete", "future_driver_provider_Q_connected", "old_process_receipt_claimed"]);
        need(same(selected.original_limits, {worker_seconds: 900, custody_seconds: 600,
          outer_retained_seconds: 2040, file_bytes: 67108864, tree_bytes: 1073741824}),
          "same original selected-worker limits");
        fact(selected.input, repository && repository + "/" + AC.authorities.selected_worker_input.path,
          AC.authorities.selected_worker_input);
        need(Array.isArray(selected.selected_rows) && selected.selected_rows.length === 86 &&
          new Set(selected.selected_rows.map(row => row.chosen_original_member)).size === 86 &&
          sameArray(selected.selected_rows.map(row => row.chosen_original_member).sort(),
            Object.keys(plan).sort()), "complete selected row domain without aliases or omissions");
        const originalInput = archiveInputs.original_recovery_input, groups = {source70: 0, client14: 0, toolchain: 0};
        selectedRows = [];
        for (const row of selected.selected_rows) {
          const wanted = plan[row.chosen_original_member];
          need(wanted && row.relative_path === wanted.output_name, "fixed selected source relative name");
          const dir = wanted.group === "source70" ? originalInput.source_output_directory :
            wanted.group === "client14" ? originalInput.client_output_directory :
            originalInput.toolchain_output_directory;
          const expectedRole = wanted.group === "source70" ? "source70" :
            wanted.group === "client14" ? "hardsigmoid-client14" :
            Object.keys(originalInput.toolchain).find(key => originalInput.toolchain[key].file === wanted.output_name);
          need(row.role === expectedRole && row.original_manifest_entry &&
            row.original_manifest_entry.bytes === wanted.bytes &&
            row.original_manifest_entry.sha256 === wanted.sha256,
            "original complete selected role/name and two fixed source identities");
          const beforeMode = fact(row.retained_source_fact,
            custodyRoot && custodyRoot + "/restored/" + row.chosen_original_member);
          const afterMode = fact(row.current_source_fact, output && output + "/" + dir + "/" + row.relative_path);
          need(row.retained_source_fact.identity.bytes === wanted.bytes &&
            row.retained_source_fact.identity.sha256 === wanted.sha256 &&
            sameID(row.retained_source_fact.identity, row.current_source_fact.identity),
            "reported selected-original and current-output entire bytes agree");
          const historical = row.original_manifest_entry.physical;
          need(historical && fields.every(name => Object.prototype.hasOwnProperty.call(historical, name)),
            "all nine original historical fields are retained without narrowing their type domain");
          for (const name of fields) exactInteger(historical[name]);
          need(exactInteger(historical.st_size) === BigInt(wanted.bytes), "historical exact file size");
          const originalMode = exactInteger(historical.st_mode) & 0o777n;
          need(wanted.group === "toolchain" ? afterMode === 0o755n :
            beforeMode === originalMode && afterMode === originalMode,
            "retained source modes or explicit tool0755");
          groups[wanted.group]++;
          if (snapshot) {
            for (const f of [row.retained_source_fact, row.current_source_fact]) {
              const saved = snapshot.files && snapshot.files[f.path];
              need(saved && saved.bytes === f.identity.bytes && saved.sha256 === f.identity.sha256 &&
                same(saved.physical, f.physical), "selected172 facts remain in original current watch table");
            }
          }
          selectedRows.push({role: row.role, relative_path: row.relative_path,
            chosen_original_member: row.chosen_original_member,
            original: row.retained_source_fact, current: row.current_source_fact});
        }
        need(same(groups, {source70: 70, client14: 14, toolchain: 2}), "entire retained70/14/2 source domain");
        const cRead = selected.archive_custody_readback;
        need(cRead && cRead.status === statuses.custody_read && cRead.profile === AC.profiles.custody &&
          cRead.independent_read_completed === true && cRead.independent_read_required === false &&
          cRead.selected_output86_created_or_verified === false &&
          cRead.original5771_physical_file_contract_claimed === false &&
          cRead.SOURCE_or_native_or_numerical_qualification === false,
          "embedded saved custody-read receipt retains its precise independent/source-only boundary");
        agreesWithBody("custody_report", cRead.report.fact, true);
        need(!custody || same(cRead.report.value, custody), "full embedded and standalone custody values agree");
        const process = selected.archive_custody_process;
        need(process && process.stopped_exact_PID_incarnations === true,
          "embedded actual custody supervisor receipt is explicit");
        fact(process.fact, output && output + "/custody-process/runner.json",
          rawRows.get(roles.custody_receipt)?.identity);
        for (const stream of ["stdout", "stderr"]) {
          const emitted = rawRows.get(roles["custody_" + stream]) || binaryRows.get(roles["custody_" + stream]);
          fact(process.streams[stream], output && output + "/custody-process/runner." + stream,
            emitted && emitted.identity);
        }
        const cReceipt = full("custody_receipt");
        need(!cReceipt || same(process.value, cReceipt), "entire embedded actual custody receipt agrees");
        agreesWithBody("current_readback", selected.complete_current_readback);
      }
      if (summary) {
        need(summary.status === statuses.selected_report && summary.profile === AC.profiles.selected &&
          summary.source70_count === 70 && summary.hardsigmoid_client14_count === 14 &&
          summary.retained_toolchain_count === 2, "explicit archive-selected summary");
        noClaims(summary, ["actual_HIA_compilation", "actual_HIA_execution",
          "historical_numerical_qualification_transferred", "old5771_physical_contract_claimed",
          "driver_provider_Q_connected"]);
        agreesWithBody("selected_report", summary.report);
      }
      if (driver) {
        need(driver.status === statuses.driver_readback && driver.profile === AC.profiles.provider &&
          driver.independent_selected_read_status === statuses.selected_read &&
          driver.independent_selected_read_completed === true &&
          same(driver.selected_worker_program, AC.authorities.selected_worker_program) &&
          same(driver.selected_worker_input, AC.authorities.selected_worker_input) &&
          (!directory || driver.count_root === directory && driver.recovery_scope === directory + "/recovery"),
          "new real driver independently reads selected output rather than reusing old restore PASS");
        noClaims(driver, ["old5771_physical_contract_claimed", "old_restore_PASS_reused",
          "actual_HIA_execution", "numerical_qualification", "qualification_transferred"]);
        id(driver.provider_input);
        need(sameID(driver.provider_input, AC.authorities.provider_input) &&
          (!repository || driver.provider_input.path === repository + "/" + AC.authorities.provider_input.path),
          "complete new driver binds the actual provider input");
        agreesWithBody("selected_report", driver.independently_read_selected_report);
        agreesWithBody("selected_summary", driver.independently_read_selected_summary);
        const workerReceipt = full("selected_worker_receipt");
        need(!workerReceipt || same(driver.complete_selected_worker_supervisor.value, workerReceipt),
          "complete driver summary embeds the actual worker supervisor value");
      }
      if (snapshot) {
        need(snapshot.files && !Array.isArray(snapshot.files) && typeof snapshot.scope === "string" &&
          snapshot.scope.includes("not a5771 physical-file table"),
          "watch table explicitly does not claim original5771 independent physical files");
        for (const [path, row] of Object.entries(snapshot.files)) {
          need(path.startsWith("/") && !path.includes("\0") && Number.isSafeInteger(row.bytes) &&
            row.bytes >= 0 && /^[0-9a-f]{64}$/.test(row.sha256), "whole saved watch-row two-identity shape");
          physical(row.physical, row.bytes);
        }
      }
      const selectedRunner = runner(roles.selected_worker_receipt, 900);
      const custodyRunner = runner(roles.custody_receipt, 600);
      function argvMatches(observation, program, input) {
        if (!directory || !observation.receipt) return null;
        const v = observation.receipt, a = v.argv;
        const tail = ["-I", "-S", "-B", repository + "/" + program.path, "run",
          "--repository", repository, "--retained-root", retainedRoot, "--count-root", directory,
          "--input", repository + "/" + input.path, "--input-sha256", input.sha256];
        // Fixed S.execute passes cwd to Popen but does not record cwd in runner.json.
        // This check observes only full argv; cwd remains a fixed-producer source contract.
        return Array.isArray(a) && typeof a[0] === "string" && a[0].endsWith("/python3.12") &&
          sameArray(a.slice(1), tail);
      }
      selectedRunner.exact_archive_worker_argv = argvMatches(selectedRunner,
        AC.authorities.selected_worker_program, AC.authorities.selected_worker_input);
      custodyRunner.exact_archive_custody_argv = argvMatches(custodyRunner,
        AC.authorities.archive_custody_program, AC.authorities.archive_custody_input);
      let packetsVerified = false;
      const workerOut = rawRows.get(roles.selected_worker_stdout);
      const custodyOut = rawRows.get(roles.custody_stdout);
      const workerReceipt = full("selected_worker_receipt"), custodyReceipt = full("custody_receipt");
      if (workerOut && custodyOut && workerReceipt && custodyReceipt &&
          workerReceipt.exit_code === 0 && custodyReceipt.exit_code === 0) {
        need(workerOut.raw.startsWith(custodyOut.raw), "complete original custody stdout prefix, no byte discard");
        const cPacket = codec.parseBody(custodyOut.raw).value;
        const wPacket = codec.parseBody(workerOut.raw.slice(custodyOut.raw.length)).value;
        need(sameArray(Object.keys(cPacket).sort(), ["status", "profile", "report",
          "independent_read_completed", "independent_read_required",
          "selected_output86_created_or_verified", "output_tree_bytes"].sort()) &&
          sameArray(Object.keys(wPacket).sort(), ["status", "profile", "report", "summary",
          "independent_read_completed", "independent_read_required", "output_tree_bytes"].sort()),
          "both whole original CLI packet field sets, not discarded prefixes or permissive JSON");
        need(cPacket.status === statuses.custody_saved && cPacket.profile === AC.profiles.custody &&
          cPacket.independent_read_completed === false && cPacket.independent_read_required === true &&
          cPacket.selected_output86_created_or_verified === false &&
          wPacket.status === statuses.selected_saved && wPacket.profile === AC.profiles.selected &&
          wPacket.independent_read_completed === false && wPacket.independent_read_required === true,
          "exact two source-only SAVED packets, never an independent read or one collapsed JSON");
        agreesWithBody("custody_report", cPacket.report, true);
        agreesWithBody("selected_report", wPacket.report);
        agreesWithBody("selected_summary", wPacket.summary);
        for (const packet of [cPacket, wPacket])
          need(Number.isSafeInteger(packet.output_tree_bytes) && packet.output_tree_bytes >= 0 &&
            packet.output_tree_bytes <= 1073741824, "original1GiB saved-output count bound");
        need(!driver || driver.independently_read_output_tree_bytes === wPacket.output_tree_bytes,
          "worker saved packet and independent driver summary agree on entire output size");
        need(!selected || selected.archive_custody_readback.output_tree_bytes === cPacket.output_tree_bytes,
          "custody saved packet and independent custody read agree on entire custody size");
        packetsVerified = true;
      }
      const terminalPath = ["source", "original_SOURCE_state", "complete_original4395_SOURCE_state",
        "original_recovery_terminals"];
      const terminalValue = commonValue && at(commonValue, terminalPath);
      if (terminalValue) {
        need(terminalValue.schema === schemas.terminals, "common report preserves explicit new terminal schema");
        noClaims(terminalValue, ["old_restore_process_required", "old_restore_PASS_reused",
          "old5771_physical_contract_claimed", "qualification_transferred"]);
        need(!Object.prototype.hasOwnProperty.call(terminalValue, "restore"),
          "new custody receipt never masquerades as old restore-process");
        if (custody) agreesWithBody("custody_report", terminalValue.archive_custody_report, true);
      }
      const completeReports = ["selected_report", "selected_summary", "driver_readback",
        "current_readback", "custody_report"].every(name => rawRows.has(roles[name]));
      const completeStreams = [selectedRunner, custodyRunner].every(r =>
        r.saved_normal_stop_fields === true && r.receipt.exit_code === 0 &&
        r.exact_timeout_in_saved_receipt === true &&
        r.streams.every(s => s.body_verified && s.whole_identity_agrees_with_receipt) &&
        r.receipt.stderr_bytes === 0);
      const complete = completeReports && completeStreams && packetsVerified && contextMatch === true &&
        selectedRunner.exact_archive_worker_argv === true && custodyRunner.exact_archive_custody_argv === true;
      return {
        schema: "heptatorch.retained-r46.archive-custody-capture-observation.v1",
        status: complete ? "COMPLETE_SAVED_ARCHIVE_SELECTED_EVIDENCE_OBSERVED_NO_QUALIFICATION" :
          "INCOMPLETE_ARCHIVE_SELECTED_EVIDENCE_OBSERVED",
        complete, contract: ARCHIVE_COLLECTOR_CONTRACT, authorities: AC.authorities,
        domain: AC.domain, limits: AC.limits,
        reports: ["selected_report", "selected_summary", "driver_readback", "current_readback", "custody_report"]
          .map(name => ({name, ...roleMap.get(roles[name]), schema: schemas[name]})),
        selected_rows: selectedRows, watch_table_entries_observed: snapshot ? Object.keys(snapshot.files).length : null,
        selected_worker: selectedRunner, custody_process: custodyRunner,
        original_two_stdout_packets_completely_verified: packetsVerified,
        source_only_SAVED_stdout_is_not_independent_STOPPED_read: true,
        driver_independent_read_status_reported: driver ? driver.independent_selected_read_status : null,
        complete_common_report_terminal_path: terminalPath,
        embedded_terminal_value_observed: !!terminalValue,
        embedded_terminal_does_not_upgrade_standalone_role_availability: true,
        logical_member_ledger: custody ? {fact: custody.complete_logical_members,
          schema_expected_from_fixed_source: schemas.logical_members,
          reported_members: custody.logical_files, reported_bytes: custody.logical_bytes,
          standalone_original_body_received: false, physical5771_contract_claimed: false} : null,
        all_current_physical_claims_are_saved_report_observations_not_a_live_reread: true,
        original_report_raws_available_through_unchanged_getWhole: true,
        original_complete_cold_raw_available_through_unchanged_getCompleteColdReport: true,
        old_restore_PASS_reused: false, native_or_numerical_qualification: false
      };
    }
    const archiveRecovery = archiveObservation();
    const fullBudgetAudit = worker && worker.value.complete_output_tree_budget_audit;
    if (fullBudgetAudit)
      need(fullBudgetAudit.schema === "heptatorch.output-tree-budget-failure.v2" &&
        (fullBudgetAudit.ledger_complete === true || fullBudgetAudit.ledger_complete === false) &&
        fullBudgetAudit.completeness === (fullBudgetAudit.ledger_complete ?
          "complete" : "partial_after_first_overflow"),
        "preserve the actual v2 complete or partial overflow ledger without upgrading it");
    const budgetAuditObservation = worker ? {
      original_failure_role: "cold-worker-failure",
      original_body_identity: rawRows.get("cold-worker-failure").identity,
      preservation: worker.value.output_tree_budget_audit_preservation || null,
      embedded_ledger_schema: fullBudgetAudit ? fullBudgetAudit.schema : null,
      embedded_ledger_complete: fullBudgetAudit ? fullBudgetAudit.ledger_complete : null,
      embedded_ledger_completeness: fullBudgetAudit ? fullBudgetAudit.completeness : null,
      complete_original_failure_value_retained_below: true,
      complete_original_failure_raw_available_via_getWhole: true,
      no_missing_or_indexed_ledger_synthesized: true,
      output_tree_limit_bytes: 1073741824, original_limit_failure_is_not_success: true
    } : {availability: roleMap.get("cold-worker-failure").availability,
      no_missing_or_indexed_ledger_synthesized: true};
    const finding = {
      schema: "heptatorch.fixed-main4403-main-thread-capture-readback.finding.v1",
      status: requiredBodiesComplete && packetRosterComplete && common && archiveRecovery.complete ?
        "FIXED_NEW_ARCHIVE_CAPTURE_REQUIRED_REPORT_BODIES_READ_NO_QUALIFICATION" :
        "INCOMPLETE_FIXED_NEW_ARCHIVE_CAPTURE_VISIBLE_REPORTS_READ",
      evidence_completeness: {
        required25: requiredBodiesComplete ? "COMPLETE_ORIGINAL_BODIES" : "INCOMPLETE",
        original_common_report: common ? "COMPLETE_ORIGINAL_BODY" : "INCOMPLETE",
        packet_role_roster: packetRosterComplete ? "COMPLETE_ROLE_ROSTER" : "INCOMPLETE",
        all536_declared_bodies: allDeclaredBodiesComplete ? "COMPLETE_ORIGINAL_BODIES" : "INCOMPLETE",
        all538_packet_roster: diagnosticPacketRosterComplete ? "COMPLETE_ROLE_ROSTER" : "INCOMPLETE",
        optional_diagnostic_sidecars: mainThreadObservations.map(row => ({role: row.role, status: row.status})),
        diagnostic_incompleteness_does_not_change_original536_gates: true,
        archive_custody_and_selected_reports: archiveRecovery.complete ? "COMPLETE_SAVED_EVIDENCE" : "INCOMPLETE",
        saved_reports_do_not_establish_independent_STOPPED_read: true,
        complete_transport_does_not_grant_native_or_numerical_qualification: true
      },
      target: T, capture: capturePin, terminal: id(terminal.identity),
      original_run_conclusion: cap.original_run_conclusion,
      original_job_conclusion: cap.original_job_conclusion,
      original_failure_steps: cap.original_failure_steps || [],
      source_program: I.source_program, source_authorities: I.source_authorities,
      source_profile: I.source_profile, observing_profile: I.observing_profile,
      expected_census: I.expected_census,
      complete_current_execution_metadata_read: {
        workflow_input: I.workflow_input, Q: interfaces.Q, Q_input: interfaces.Q_input,
        outer: interfaces.outer, preflight: interfaces.preflight,
        materializer: interfaces.materializer, batch: I.batch,
        no_SOURCE_body_or_live_gate_reexecution: true},
      current_job_context: context, fixed_current_context_match: contextMatch,
      preflight_expected: {files: W.file_count, compiled_python: W.python_count,
        full_file_bytes: W.full_file_bytes, workflow_input: I.workflow_input},
      source_gates_not_rerun_by_report_readback: true,
      transport: {console_bytes: transport.wireBytes, console_limit: W.console_bytes,
        packet_count: transport.packetCount, expected_roles: 538, original_roles: 536,
        optional_diagnostic_roles: 2, observed_roles: transport.groups.length,
        whole_utf8: decoded.rows.length, whole_binary: decoded.binary.length,
        index_only: roleFacts.filter(r => r.availability === "INDEX_ONLY").length,
        missing: roleFacts.filter(r => r.availability === "MISSING").length,
        not_emitted: roleFacts.filter(r => r.availability === "NOT_EMITTED").length,
        incomplete_transport: roleFacts.filter(r => r.availability === "INCOMPLETE_TRANSPORT").length,
        required_whole: W.required_success_whole_roles.map(role => ({
          role, availability: roleMap.get(role).availability,
          whole_original_bytes_verified: roleMap.get(role).original_body_verified
        })),
        all25_required_original_bodies_visible: W.required_success_whole_roles.every(role =>
          roleMap.get(role).original_body_verified),
        complete_capture_is_not_complete_all_files: true},
      roles: roleFacts,
      workflow: ["preflight-report-json", "workflow-summary-json", "workflow-report-json",
        "failed-tool-retention-json", "failed-tool-retention-error-json", "emission-stop-error-json"].map(role => {
        const v = json(role);
        return {role, availability: roleMap.get(role).availability,
          identity: roleMap.get(role).identity,
          report: v ? pick(v.value, ["schema", "status", "input", "files", "compiled_python", "full_file_bytes",
            "all_original_phases_completed", "complete_cold_report", "error", "primary_error"]) : null,
          observing_evidence: v && Array.isArray(v.value.observing_SOURCE_evidence) ?
            v.value.observing_SOURCE_evidence.map(e => ({...pick(e, ["path", "state", "identity",
              "original_file_retained", "complete_value_in_successful_cold_report"]),
              embedded_report: e.value ? pick(e.value, ["schema", "status", "profile", "phase", "type", "message"]) : null,
              reported_census: at(e, ["value", "source_checks", "census"]) || null,
              full_value_available_via_getJSON: !!e.value})) : null,
          full_original_body_available_via_getJSON: !!v};
      }),
      controller: [runner("controller-parent-runner-json", 12424),
        runner("phase-run-runner-json", 11524), runner("phase-read-runner-json", 600)],
      phases: phaseRows,
      batch: {program: I.batch.program, cap_seconds_each_run_read: 600, stage_order: I.batch.stage_order,
        run: batchStdout("run"), independent_read: batchStdout("read"),
        whole_failure: batchFailure ? {identity: rawRows.get("source-cascade-source-failure").identity,
          value: batchFailure.value} : null,
        whole_saved_report: json("source-cascade-complete-source-report") ?
          {identity: rawRows.get("source-cascade-complete-source-report").identity,
           report: pick(json("source-cascade-complete-source-report").value,
             ["schema", "status", "profile", "stage_order", "unit_parse_reuse",
              "every_original_full_report_recomputed", "every_original_physical_source82_client14_read"])} : null,
        stages: stageReports, cache_hit_or_speedup_inferred: false},
      worker_failure: worker ? {identity: rawRows.get("cold-worker-failure").identity, value: worker.value} : null,
      cold_builds: [cold("cold-a"), cold("cold-b")],
      complete_cold_report: commonSummary, report_sizes: reportSizes,
      archive_recovery: archiveRecovery, output_tree_budget_audit: budgetAuditObservation,
      main_thread_diagnostics: mainThreadObservations,
      report_limits: I.report_limits, json_parse_failures: parseFailures,
      whole_read_inventory: Array.from(inventory.values()),
      scope: {new_capture_only: true, no_old_terminal_or_entry_replay: true,
        no_Actions_or_artifact_API: true, no_SOURCE_or_native_execution: true,
        no_live_process_table_reread: true, no_numerical_qualification_granted: true,
        all_original_caps_unchanged: true, INDEX_ONLY_is_not_body: true,
        missing_is_not_automatically_unreached: true,
        author_relationship: I.author_relationship}
    };
    return {finding,
      getWhole: role => rawRows.get(role) || binaryRows.get(role) || null,
      getJSON: role => json(role),
      getCompleteColdReport: () => common,
      getMainThreadDiagnostics: () => mainThreadObservations};
  }
  return Object.freeze({read});
}
