async function replayGenerator64SourceReady(ready, readBlobRaw, U) {
  if (ready.schema !== "heptatorch.main3908.generator-probe64.ready.v1")
    throw new Error("exact Generator64 source Ready");
  const received = [];
  function identity(raw) { return U.identity(raw); }
  function bind(raw, pin, label) {
    if (typeof raw !== "string") throw new Error("whole immutable text required: " + label);
    const actual = identity(raw);
    if (actual.bytes !== pin.bytes || actual.sha256 !== pin.sha256)
      throw new Error("whole immutable identity: " + label);
    return raw;
  }
  async function get(pin, label) {
    return bind(await readBlobRaw(pin.blob || pin.blob_sha), pin, label);
  }
  const mapRaw = await get(ready.input_map, "input map");
  received.push({label:"input map",...ready.input_map});
  const reviewer = await get(ready.reviewer, "reviewer");
  received.push({label:"reviewer",...ready.reviewer});
  const expected = await get(ready.expected_review, "expected review");
  received.push({label:"expected review",...ready.expected_review});
  const map = JSON.parse(mapRaw), input = {};
  if (map.inputs.length !== map.expected_count) throw new Error("complete source input population");
  const reads = await Promise.allSettled(map.inputs.map(row => get(row, row.role)));
  for (let index = 0; index < reads.length; index++) {
    const result = reads[index], row = map.inputs[index];
    if (result.status !== "fulfilled") throw result.reason;
    input[row.role] = result.value;
    received.push({label:row.role,blob:row.blob,bytes:row.bytes,sha256:row.sha256});
  }
  const review = new Function(reviewer + ";return reviewGenerator64;")()(input, map, U);
  const actualRaw = JSON.stringify(review, null, 2) + "\n";
  if (actualRaw !== expected) throw new Error("complete source reviewer output differs");
  if (ready.production_files.length !== 7) throw new Error("seven source production files");
  for (const row of ready.production_files) {
    const declared = map.inputs.find(value => value.role === row.role);
    if (!declared || declared.path !== row.path || declared.blob !== row.blob
        || declared.bytes !== row.bytes || declared.sha256 !== row.sha256)
      throw new Error("complete production file binding " + row.path);
    bind(input[row.role], row, row.path);
  }
  return {
    schema:"heptatorch.main3908.generator-probe64.fresh-source-replay.v1",
    status:"PASS_COMPLETE_SOURCE_ONLY_REPLAY",
    complete_received_inputs:received,
    complete_input_count:map.expected_count,
    complete_input_bytes:map.expected_bytes,
    review_identity:identity(actualRaw),
    complete_source_review:review,
    production_files:ready.production_files,
    all7_production_whole_files_bound:true,
    original_archive_decoded:false,
    CPython_or_native_executed:false,
    actual_joint_source_identity:null,
    actual_joint_costs:null,
    source_preflight_pending:true,
    runtime_qualification:"HOLD"
  };
}
