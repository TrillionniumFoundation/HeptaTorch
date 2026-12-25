async function runIntegratedRootSeedFunctionalAdapterReview(IO, H) {
  const reviewPin = {"path":"continuation/integrated_root_seed_profile_v1/review_functional_adapters.js","blob_sha":"651ebbc1cba61a3027cc285348a1251d5cf5d9b9","bytes":11753,"sha256":"7cfa08302b219e52c8c6a1d5ecc172c941c0850dc79bac2ab2547458570ff99d"};
  const derivationPin = {"path":"continuation/integrated_root_seed_profile_v1/complete-functional-adapter-derivation.json","blob_sha":"7aa89021f80b071cf8d207d3433a4951c792ca5b","bytes":458934,"sha256":"1841e65ff3bb023c7141b5f0444fb2bd71b49241de8c2e2c967f3ccccc783faa"};
  const wheelIndexPin = {"path":"continuation/i64_heaviside_v1/receipt-contract-v1/original-wheel-anchor/index.json","blob_sha":"e8c3b503d7ef9d33fd47c32616475039fb1d8cbf","bytes":2688,"sha256":"be7230fa0be3f28c9b3d699039171fb9f2c820e7826e5f908fce07ae0167324b"};
  const findingPin = {"path":"continuation/integrated_root_seed_profile_v1/complete-functional-adapter-hosted-review.json","blob_sha":"d03157d1520007cc3b7cbaae651e749d7e6371e8","bytes":340399,"sha256":"686b8cd4f9aa9c98175bbb4ff656fdf7a8ea67c21d72388fb031e762af4436b9"};
  const raw = await IO.read(reviewPin);
  const actual = H.identity(raw);
  for (const key of ["blob_sha", "bytes", "sha256"])
    if (actual[key] !== reviewPin[key]) throw Error("complete fixed adapter reviewer identity");
  const review = Function("return (" + raw + "\n);")();
  const result = await review(IO, H, derivationPin, wheelIndexPin);
  const expected = await IO.read(findingPin);
  const observed = JSON.stringify(result, null, 2) + "\n";
  if (observed !== expected) throw Error("complete independent root-seed adapter finding differs");
  return result;
}
