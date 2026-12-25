async function runIntegratedRootSeedTwoJobWorkflowReview(IO,H) {
  const REVIEW = {"path":"continuation/integrated_root_seed_profile_v1/review_two_job_workflow.js","blob_sha":"c3d2321a73d91d0fdfc04f53211bbfaea600ae4a","bytes":21961,"sha256":"5c3d3353ea2c41a055e1343ed8a3cbbe6b2aeb5bc29adeef43c28e8191e6945b"};
  const DERIVATION = {"path":"continuation/integrated_root_seed_profile_v1/complete-two-job-workflow-derivation.json","blob_sha":"9611ff11e233df9c7ff01858fe2ce8c0ab63dcf5","bytes":171225,"sha256":"6344b7eeb081ac91b71adcd06702533c750d94f3a67ad5d287f2a6b497785b84"};
  const WHEEL_INDEX = {"path":"continuation/i64_heaviside_v1/receipt-contract-v1/original-wheel-anchor/index.json","blob_sha":"e8c3b503d7ef9d33fd47c32616475039fb1d8cbf","bytes":2688,"sha256":"be7230fa0be3f28c9b3d699039171fb9f2c820e7826e5f908fce07ae0167324b"};
  const FINDING = {"path":"continuation/integrated_root_seed_profile_v1/complete-two-job-hosted-review.json","blob_sha":"be8fa9bc7fa31414734f881f81b7bdb9d6de4b14","bytes":645014,"sha256":"74748de3a7621882610ef6e855f73ebe54f2bf91d76fe9155e9039c7e146818f"};
  async function complete(pin) {
    const raw = await IO.read(pin);
    const actual = H.identity(raw);
    for (const field of ["blob_sha", "bytes", "sha256"]) if (actual[field] !== pin[field]) throw new Error("complete two-job review identity: " + field);
    return raw;
  }
  const review = Function("return " + await complete(REVIEW))();
  const result = await review(IO,H,DERIVATION,WHEEL_INDEX);
  const sealed = await complete(FINDING);
  if (JSON.stringify(result,null,2) + "\n" !== sealed) throw new Error("complete independent root-seed two-job finding differs");
  return result;
}
