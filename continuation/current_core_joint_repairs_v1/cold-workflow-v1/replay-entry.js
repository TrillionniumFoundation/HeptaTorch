async function replayJointCold(H, IO) {
  const inputPin = {
  "path": "continuation/current_core_joint_repairs_v1/cold-workflow-v1/review-input.json",
  "blob_sha": "40b0614de307e313de04f5faf292a9acfb859d48",
  "bytes": 4065,
  "sha256": "4cbcf93a6a15807926c0a5cd20b20f8a1335c551cbb2953151a5ecba23ce085a"
};
  const findingPin = {
  "path": "continuation/current_core_joint_repairs_v1/cold-workflow-v1/complete-review.json",
  "blob_sha": "2c85a0d43aaa417de507f2545b25283e236a882b",
  "bytes": 116525,
  "sha256": "bf75d922d98e87507d3097f7027f8dc49cef31e58635a9987895c81a3e3dfcab"
};
  const spec = JSON.parse(await IO.read(inputPin));
  const program = await IO.read(spec.review_program);
  const actual = await Function("return (" + program.trim() + ")")()(spec, H, IO);
  function canonical(v) {
    return Array.isArray(v) ? v.map(canonical) : v && typeof v === "object"
      ? Object.fromEntries(Object.keys(v).sort().map(k => [k, canonical(v[k])])) : v;
  }
  const raw = JSON.stringify(canonical(actual), null, 2) + "\n";
  if (raw !== await IO.read(findingPin)) throw Error("whole sealed cold construction differs");
  return {status:"PASS_COMPLETE_SEALED_JOINT_COLD_REPLAY", complete_report:actual,
    complete_report_identity:H.identity(raw), actual_CPython:false, actual_HIA_compilation:false,
    actual_HIA_execution:false, actual_Torch:false, native_numeric_qualification:false};
}
