"use strict";
async function replayCanonicalHeldWholeOriginal(H, IO) {
  const P = {"reviewer":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-canonical-held-source/37a66463081cfd802235af8078690268ab5cdab7/independent-whole-peer-v1/review_whole_source.js","blob_sha":"b1028b6f52fb87a027ccbf2698a7dede15ad13f6","bytes":13151,"sha256":"5a8c941f3a9b12d69825858dd13a2ee091c3382985b8ae8699697395e22ebeb6"},"expectations":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-canonical-held-source/37a66463081cfd802235af8078690268ab5cdab7/independent-whole-peer-v1/review-expectations.json","blob_sha":"b188fe192c583a205d5d156197148a6ff33a25eb","bytes":88935,"sha256":"5525706578f6a95b41abc7a2a7db12815f0e09854defa64f4c69db2a046fc4d0"},"strict_decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/f64-stopped-diagnostic-source/1b833ca44972b7a15fa8f3d9bb4600132400c57a/independent-readback-v1/decode_complete_source.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-canonical-held-source/37a66463081cfd802235af8078690268ab5cdab7/original-report-v1/complete-original-report.json","blob_sha":"1ce6db549520076c44643a6bd3df3e0d55e71fbe","bytes":23203,"sha256":"0cac0659a8038afa4b84fb800c6d04cb27878a4a9ef83529d24019c41c52a678"},"reader_decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-canonical-held-artifact-reader-v1/decode_complete_manifest.js","blob_sha":"24ec8a2f4d089f7d611af6f9117f2b6d47670eee","bytes":14071,"sha256":"28db3c0f20df6192b2aac7a59da00724e4bda47851ea523a6a041d110facb2e2"},"reader_request":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-canonical-held-artifact-reader-v1/session-request.json","blob_sha":"aa7e9820237148dddc9d804a08f43447b4f0f23c","bytes":9972,"sha256":"83a1cead5aef2efad4011762a31d715f002ccb7a640630e7cec73c0ea4faa6d1"},"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-canonical-held-artifact-reader-v1/actual/d689b2916092b0ba8e9a7c251ecc1e4acadcc3f0/capture.json","blob_sha":"6665307513e0492b0f8a25184b3056bcaeb9ed0b","bytes":2287,"sha256":"fc3749de32a37061948927d213975378f7a65b4648acf3cb944c90be483918f4"},"terminal":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-canonical-held-artifact-reader-v1/actual/d689b2916092b0ba8e9a7c251ecc1e4acadcc3f0/complete-terminal.txt","blob_sha":"301852f3465d96f717ddde1f027b78391050126b","bytes":56145,"sha256":"a9d28ae3315b4873145ba31a23f79cc7661896e292773b00134707ee95e5e5f4"}};
  const files = new Map();
  async function read(pin) {
    if (!pin || !Number.isInteger(pin.bytes) || pin.bytes < 1 || pin.bytes > 1048576) throw Error("complete immutable input bound");
    const key = pin.path + "@" + pin.blob_sha;
    if (files.has(key)) return files.get(key).raw;
    const raw = await IO.read(pin), id = H.identity(raw);
    if (id.blob_sha !== pin.blob_sha || id.bytes !== pin.bytes || id.sha256 !== pin.sha256) throw Error("complete immutable input identity");
    files.set(key, {pin, raw}); return raw;
  }
  const E = JSON.parse(await read(P.expectations));
  const source = await read(P.reviewer);
  const strict = Function((await read(P.strict_decoder)) + ";return createStoppedDiagnosticSourceDecoder")()(H);
  for (const pin of E.source_programs.concat(E.complete_dependency_pins)) await read(pin);
  const fixture = JSON.parse(await read(E.original_core_fixture));
  const wrapper = JSON.parse(await read(E.original_wrapper_input));
  const component = JSON.parse(await read(E.original_component));
  const gateRaw = await read(E.original_gate);
  const historical = JSON.parse(await read(E.original_historical_manifest));
  await read(E.original_visible_input);
  const manifestRaw = await read(P.manifest), manifest = JSON.parse(manifestRaw);
  if (manifest.reports.length !== 1 || manifest.reports[0].role !== "canonical" || manifest.reports[0].member !== "source-report.json" || manifest.reports[0].parts.length !== 4) throw Error("exact original report role and parts");
  let offset = 0, raw = "";
  for (const [ordinal, part] of manifest.reports[0].parts.entries()) {
    if (part.ordinal !== ordinal || part.offset !== offset) throw Error("contiguous original report parts");
    const piece = await read(part.pin);
    raw += piece; offset += H.utf8(piece).length;
  }
  const want = E.expected_original_report, whole = H.identity(raw);
  if (whole.blob_sha !== want.blob_sha || whole.bytes !== want.bytes || whole.sha256 !== want.sha256) throw Error("original report whole identity");
  const terminal = await read(P.terminal), capture = JSON.parse(await read(P.capture));
  const intent = JSON.parse(await read(capture.intent)), response = JSON.parse(await read(capture.wrapper.pin));
  const provenance = [];
  function check(label, ok) { if (!ok) throw Error(label); provenance.push(label); }
  check("complete retained CallToolResult has no error", response.isError === false);
  check("whole captured original terminal equals retained connector body", response.structuredContent.content === terminal);
  check("capture and original intent bind exact R142 run job head", capture.run === 51469610524 && intent.run === capture.run && capture.job === 159055148326 && intent.job === capture.job && capture.head === intent.head && capture.head === "d689b2916092b0ba8e9a7c251ecc1e4acadcc3f0");
  check("actual run and job completed success", intent.run_metadata.status === "completed" && intent.run_metadata.conclusion === "success" && intent.job_metadata.status === "completed" && intent.job_metadata.conclusion === "success");
  check("all actual source and capture job steps terminal successful or explicitly skipped", intent.job_metadata.steps.every(x => x.status === "completed" && ["success", "skipped"].includes(x.conclusion)));
  check("root retained single log acquisition is closed", capture.log_GET_count === 1 && capture.maximum_log_GETs === 1 && capture.transport_stop_reason === null);
  const decode = Function((await read(P.reader_decoder)) + ";return decodeCanonicalHeldArtifactManifest")();
  const decoded = decode(terminal, H, JSON.parse(await read(P.reader_request)));
  check("retained frame decoder reconstructs complete exact manifest", decoded.raw === manifestRaw);
  check("actual reader original18 and combined40 whole SOURCE bytes verified", decoded.reader_SOURCE_reports_whole_verified === true);
  check("fixed immutable part manifest body was not canonicalized", H.identity(raw).sha256 === manifest.reports[0].identity.sha256 && manifest.original_reports_JSON_reserialized === false);
  const X = {
    original_identity: want, fixture, fixture_pin: E.original_core_fixture,
    wrapper, component, gate_raw: gateRaw, controls: E.controls,
    ast_definitions: E.complete_ast_definitions,
    finite_plans: E.complete_finite_plan_expectations,
    historical_manifest: historical, original_index_raw_JSON: E.original_INDEX.original_raw_JSON
  };
  const semantic = Function(source + ";return reviewCanonicalHeldWholeOriginal")()(H, strict.parseBody, raw, X);
  return {
    schema: "heptatorch.canonical-held.whole-original.independent-replay.v1",
    status: "PASS_WHOLE_ORIGINAL_HELD_SOURCE_SEMANTICS",
    semantic, reader_provenance_checks: provenance, reader_context: decoded.context,
    complete_immutable_files: Array.from(files.values()).map(x => x.pin),
    complete_immutable_file_bytes: Array.from(files.values()).reduce((n, x) => n + x.pin.bytes, 0),
    complete_original_raw_reassembled_from_four_parts: whole,
    original_report_not_JSON_reserialized: true,
    archive_or_storage_or_log_GETs_by_peer: 0,
    refs_or_trees_or_commits_written_by_peer: false,
    native_admission_granted: false, current_canonical_admission_SOURCE: false
  };
}
