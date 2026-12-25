(async function runInstalledProfileIsolatedWorkflowReview(IO,H) {
  const reviewer = {"path":"continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/review_workflow.js","blob_sha":"891d848b330abb5e950196c4062c7e2de6a58b7c","bytes":21432,"sha256":"f92cd3e4375588566aaa0c865e76acf871b8cf0b0297963888f48d0bd4728df6"};
  const derivation = {"path":"continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/complete-derivation.json","blob_sha":"15cb98f3651bbe06f66cca7a57086406742fd475","bytes":564333,"sha256":"74cd6f916745f68b77dcbcfa2a4914f571a38f06a3d49b8fd82997d1b16dd551"};
  const expected = {"blob_sha":"051877104b643625968cb3906d65ca69d4a45e76","bytes":115955,"sha256":"deb8b6b2d6bd8e8c1feff45a9262f5d7bffcfbe692f74cd7525cc59ab6a2edf8"};
  const received = await IO.read(reviewer);
  const raw = typeof received === "string" ? received : received.raw;
  const observed = H.identity(raw);
  if (Object.keys(expected).some(key => observed[key] !== reviewer[key]))
    throw Error("complete fixed workflow reviewer identity");
  const result = await Function("return " + raw)()(IO,H,derivation);
  const sorted = value => Array.isArray(value) ? value.map(sorted) :
    value !== null && typeof value === "object" ?
      Object.fromEntries(Object.keys(value).sort().map(key => [key,sorted(value[key])])) : value;
  const encoded = JSON.stringify(sorted(result),null,2) + "\n";
  const actual = H.identity(encoded);
  if (Object.keys(expected).some(key => actual[key] !== expected[key]))
    throw Error("entire sealed workflow finding differs");
  return result;
})
