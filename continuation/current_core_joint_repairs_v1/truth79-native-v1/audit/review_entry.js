async function reviewEntry(H, IO, G) {
  const program = {"path":"continuation/current_core_joint_repairs_v1/truth79-native-v1/audit/review_package.js","blob_sha":"69a5241b274a25f14857be88aa7aaa822d82c3d1","bytes":12899,"sha256":"f94559ba2dd23b92c8336da3fddca05b01c155ff9efaab07d1c3369236358f17"};
  const input = {"path":"continuation/current_core_joint_repairs_v1/truth79-native-v1/audit/review-input.json","blob_sha":"45ceeb38451740b9bb2a3531c789aaca59000e5c","bytes":2044,"sha256":"6456005b30e8f3aafb727836ffe128d926f553c04b055365aa7a27b4f9bb8cf2"};
  const expected = {"path":"continuation/current_core_joint_repairs_v1/truth79-native-v1/audit/complete-review.json","blob_sha":"1caf24117330d87eea3aaa4aff119fb577563fbe","bytes":197957,"sha256":"704b55137226f09fa252c30c3c4dc22e9564ce90c027a6d3d0c9be3728299322"};
  const programRaw = await IO.read(program);
  const inputRaw = await IO.read(input);
  const expectedRaw = await IO.read(expected);
  const run = Function("return " + programRaw)();
  const result = await run(H, IO, G, JSON.parse(inputRaw));
  const canonical = value => Array.isArray(value) ? value.map(canonical)
    : value && typeof value === "object"
      ? Object.fromEntries(Object.keys(value).sort().map(key => [key, canonical(value[key])]))
      : value;
  const actualRaw = JSON.stringify(canonical(result), null, 2) + "\n";
  if (actualRaw !== expectedRaw) throw Error("COMPLETE_REVIEW_RESULT_BYTES_DIFFER");
  const identity = await H.identity(actualRaw);
  if (identity.blob_sha !== expected.blob_sha || identity.bytes !== expected.bytes
      || identity.sha256 !== expected.sha256) throw Error("COMPLETE_REVIEW_THREE_IDENTITIES_DIFFER");
  return result;
}
