function verifyActualPayloadReceiver(coreSource, dependencies, fixture) {
  "use strict";
  const identity = new Function(dependencies.identity.source)().identity;
  const codec = new Function(dependencies.codec.source)();
  const parseJSON = new Function(dependencies.lossless_json.source)();
  for (const key of ["identity", "codec", "lossless_json"]) {
    const actual = identity(dependencies[key].source), expected = dependencies[key].identity;
    if (actual.bytes !== expected.bytes || actual.sha256 !== expected.sha256)
      throw new Error("complete fixed dependency bytes: " + key);
  }
  const receiver = new Function("return " + coreSource)()(identity, codec, parseJSON);
  const preparation = receiver.receivePreparation(fixture.preparation);
  if (preparation.manifest.raw !== fixture.part.manifestRaw)
    throw new Error("complete actual preparing manifest must be identical");
  const part = receiver.receivePart(fixture.part);
  const controls = [];
  function reject(name, expectedMessage, run) {
    let failure;
    try { run(); } catch (error) { failure = String(error); }
    if (!failure || !failure.includes(expectedMessage))
      throw new Error("negative control did not reject for its declared reason: " + name
        + "; observed " + failure);
    controls.push({name, observed_failure: failure, rejected: true});
  }
  const args = fixture.part, selected = receiver.profiles.case12;
  reject("incomplete actual part population", "all complete original parts are required",
    () => receiver.assemble({profile: args.profile, source: args.source,
      manifestRaw: args.manifestRaw, binding: args.binding, parts: [part]}));
  reject("failed official job", "actual receiving job completed successfully",
    () => receiver.receivePart({...args, job: {...args.job, conclusion: "failure"}}));
  reject("different immutable receiving head", "exact official receiving run",
    () => receiver.receivePart({...args, binding: {...args.binding, head: "0".repeat(40)}}));
  reject("different original source artifact", "exact original manifest schema",
    () => receiver.receivePart({...args, source: {...args.source, artifact: args.source.artifact + 1}}));
  reject("missing complete artifact finalization", "one whole original COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED",
    () => receiver.receivePart({...args, log: args.log.split("\n").filter(line =>
      !line.includes('"status": "COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED"')).join("\n")}));
  reject("corrupt stored original binary byte", "whole stored binary bytes",
    () => receiver.fromHex((part.hex[0] === "0" ? "1" : "0") + part.hex.slice(1), part.proof.part));
  reject("trailing original binary byte", "whole lowercase binary hex and exact extent",
    () => receiver.fromHex(part.hex + "00", part.proof.part));
  reject("missing original binary byte", "whole lowercase binary hex and exact extent",
    () => receiver.fromHex(part.hex.slice(2), part.proof.part));
  const rows = receiver.records(args.log);
  const chunks = rows.filter(row => row.value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
  const member = chunks[0].value.original_member, role = chunks[0].value.role;
  reject("omitted whole original compressed chunk", "complete chunk census",
    () => receiver.decodeChunks(rows.filter(row => row !== chunks[0]), member, role, part.proof.part, selected));
  reject("duplicated whole original compressed chunk", "complete chunk census",
    () => receiver.decodeChunks([...rows, chunks[0]], member, role, part.proof.part, selected));
  reject("noncontiguous original encoded offset", "exact original chunk order",
    () => receiver.decodeChunks(rows.map(row => row === chunks[0]
      ? {...row, value: {...row.value, text_offset: 1}} : row),
      member, role, part.proof.part, selected));
  reject("corrupt complete original raw identity", "whole raw identity in every chunk",
    () => receiver.decodeChunks(rows, member, role,
      {bytes: part.proof.part.bytes, sha256: "0".repeat(64)}, selected));
  const changed = JSON.parse(args.manifestRaw);
  changed.complete_payload.files[1].bundle_offset++;
  reject("overlapping complete original file interval", "unique full file and contiguous exact interval",
    () => receiver.validateManifest(JSON.stringify(changed), selected, args.source));
  reject("duplicate original manifest JSON field", "duplicate JSON object key",
    () => receiver.validateManifest(args.manifestRaw.replace('{\n', '{\n  "schema": "duplicate",\n'),
      selected, args.source));
  reject("invented per-chunk field in the original case12 format", "every original chunk field retained exactly",
    () => receiver.decodeChunks(rows.map(row => row === chunks[0]
      ? {...row, value: {...row.value, chunk_text_sha256: "0".repeat(64)}} : row),
      member, role, part.proof.part, selected));
  reject("wrong original chunk-size population", "exact original producer chunk-size population",
    () => receiver.decodeChunks(rows, member, role, part.proof.part,
      {...selected, chunkCharacters: 16384}));
  return {
    schema: "heptatorch.whole-payload-host.actual-case12-transport-verification.v1",
    status: "PASS_ACTUAL_COMPLETE_PREPARATION_AND_ONE_BINARY_PART_TRANSPORT_ONLY",
    source: identity(coreSource),
    dependencies: Object.fromEntries(["identity","codec","lossless_json"].map(key =>
      [key, dependencies[key].identity])),
    actual_preparation: preparation.proof,
    actual_part: part.proof,
    complete_actual_part_hex: part.hex,
    rejected_controls: controls,
    original_overall_receiving_run_conclusion: fixture.part.run.conclusion,
    complete_payload_reassembled: false,
    historical_Owner_contents_interpreted: false,
    short32_actual_job_executed_by_this_verification: false,
    Python_executed: false,
    compiler_executed: false,
    native_executed: false,
    Torch_executed: false,
    original_failure_reclassified: false,
    runtime_qualified: false
  };
}
