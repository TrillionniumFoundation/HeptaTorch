function createFixedMain4403Readback(H) {
  "use strict";
  const ID_KEYS = ["blob_sha", "bytes", "sha256"];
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
    need(I.schema === "heptatorch.fixed-main4403-capture-readback.input.v1" &&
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
    need(W.role_count === 536 && W.emission_roles.length === 536 &&
      W.priority_roles.length === 209 && W.required_success_whole_roles.length === 25 &&
      W.console_bytes === 2097152 && same(W.build_scope, I.build_scope) &&
      same(W.budget, I.budget) && same(W.post_capture, I.post_capture),
      "whole exact current W, census, protocols and original budgets");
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
      same(interfaces.batch, I.batch.program),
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
    const jsonRaw = await whole(IO, I.post_capture.strict_integer_codec, inventory);
    const codec = Function(jsonRaw + ";return createStoppedDiagnosticSourceDecoder;")()(H);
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
    need(terminal && terminal.storage === "complete-UTF8-parts" &&
      Array.isArray(terminal.parts) && terminal.parts.length > 0, "complete terminal parts");
    id(terminal.identity);
    const manifestRaw = await whole(IO, terminal.manifest, inventory);
    const manifest = codec.parseBody(manifestRaw).value;
    need(manifest.schema === "heptatorch.complete-UTF8-physical-parts.v1" &&
      sameID(manifest.whole_identity, terminal.identity) &&
      same(manifest.parts, terminal.parts) && manifest.whole_forward_join_verified === true &&
      manifest.partial_body_not_substituted === true, "whole terminal manifest and complete ordered list");
    const textParts = [];
    let offset = 0;
    for (let n = 0; n < terminal.parts.length; n++) {
      const row = terminal.parts[n];
      need(row.ordinal === n && row.byte_offset === offset && row.pin.bytes <= 400000,
        "exact terminal part order and byte offsets");
      const raw = await whole(IO, row.pin, inventory);
      textParts.push(raw); offset += row.pin.bytes;
    }
    const terminalRaw = textParts.join("");
    need(offset === terminal.identity.bytes && sameID(H.identity(terminalRaw), terminal.identity),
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
        const tail = ["-I", "-S", "-B", repo + "/" + I.batch.program.path,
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
    const packetRosterComplete = transport.groups.length === W.emission_roles.length &&
      transport.groups.every(group => group.kind !== "COMPLETE" ||
        group.parts_seen === group.header.parts);
    const allDeclaredBodiesComplete = roleFacts.every(row => row.original_body_verified);
    const finding = {
      schema: "heptatorch.fixed-main4403-capture-readback.finding.v1",
      status: requiredBodiesComplete && packetRosterComplete && common ?
        "FIXED_NEW_CAPTURE_REQUIRED_REPORT_BODIES_READ_NO_QUALIFICATION" :
        "INCOMPLETE_FIXED_NEW_CAPTURE_VISIBLE_REPORTS_READ",
      evidence_completeness: {
        required25: requiredBodiesComplete ? "COMPLETE_ORIGINAL_BODIES" : "INCOMPLETE",
        original_common_report: common ? "COMPLETE_ORIGINAL_BODY" : "INCOMPLETE",
        packet_role_roster: packetRosterComplete ? "COMPLETE_ROLE_ROSTER" : "INCOMPLETE",
        all536_declared_bodies: allDeclaredBodiesComplete ? "COMPLETE_ORIGINAL_BODIES" : "INCOMPLETE",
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
        packet_count: transport.packetCount, expected_roles: 536, observed_roles: transport.groups.length,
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
      getCompleteColdReport: () => common};
  }
  return Object.freeze({read});
}
