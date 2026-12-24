async function replayJointSource(H, IO) {
  const inputPin = {
  "path": "continuation/current_core_joint_repairs_v1/review-input.json",
  "blob_sha": "1d51e4c68393920e9b553e1ba13187bda8267a2e",
  "bytes": 7253,
  "sha256": "e1c9d20916e8339d6e85cb0b16f645736c68e8cf8c8bfadc151372abbfeca50d"
};
  const findingPin = {
  "path": "continuation/current_core_joint_repairs_v1/complete-review.json",
  "blob_sha": "c04d509f121a8a1467a4c2d367308958ed30ea06",
  "bytes": 118337,
  "sha256": "6bd2012fbf654b17d6d6b5d22f31f59e58d7a3c2268bcefc6ea6e3cc908025f0"
};
  const spec = JSON.parse(await IO.read(inputPin));
  const program = await IO.read(spec.review_program);
  const review = Function("return (" + program.trim() + ")")();
  const actual = await review(spec, H, IO);
  function canonical(value) {
    if (Array.isArray(value)) return value.map(canonical);
    if (value && typeof value === "object") return Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])]));
    return value;
  }
  const raw = JSON.stringify(canonical(actual), null, 2) + "\n";
  const expected = await IO.read(findingPin);
  if (raw !== expected) throw Error("complete sealed review differs");
  return {
    status: "PASS_COMPLETE_SEALED_JOINT_SOURCE_REPLAY",
    complete_report: actual,
    complete_report_identity: H.identity(raw),
    actual_CPython_execution: false,
    actual_HIA_compilation: false,
    actual_HIA_execution: false,
    actual_Torch_execution: false,
    physical_relocation_verification: false,
    qualification: false
  };
}
