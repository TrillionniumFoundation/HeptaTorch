return async function replaySharedColdBindings(IO,H) {
  const reviewer = {"path":"continuation/main64_shared_ua_source_cold_v1/binding-review-v1/review.js","blob_sha":"85657fc94eddb31730bd66d039926b5e6480f90c","bytes":19703,"sha256":"09ee4f0d31f44e7add975c49c20174ab12b5eb46500376b1f57619ea01237c7d"};
  const finding = {"path":"continuation/main64_shared_ua_source_cold_v1/binding-review-v1/findings.json","blob_sha":"71f7bc15808c0bf37df6e456c28e294f24e5ea2d","bytes":24640,"sha256":"51ec30392907a97f8080d5bb11fa8b86e90c2d43eec296b9aa35a02c5f50278d"};
  const pins = {"QD":{"path":"continuation/main64_shared_ua_source_cold_v1/cold-source-adapter-v1/complete-binding-derivation.json","blob_sha":"732b03ed4ecbc5ad89e86514f8f3f97ea6552946","bytes":616112,"sha256":"5e43526f88548c5d659751faa8951eb5be50ab22743dbd602ddce1ba53ec57f7"},"WD":{"path":"continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/complete-binding-derivation.json","blob_sha":"f8359d1416d1cfe933a067772f1b07aae57002db","bytes":835666,"sha256":"18386baf63056ad73e4a4c07dbb287c5e862faa924d8232a5de22fcbe989e754"}};
  const actual = await Function(await IO.read(reviewer))()(IO,H,pins);
  const expected = await IO.read(finding);
  if(JSON.stringify(actual,null,2)+"\n" !== expected) throw Error("complete sealed Q/outer binding finding mismatch");
  return actual;
};
