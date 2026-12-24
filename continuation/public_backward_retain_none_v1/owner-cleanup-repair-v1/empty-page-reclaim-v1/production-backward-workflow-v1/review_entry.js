async function runEmptyPageBackwardEntry(IO, H) {
  const derivationPin = {"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-backward-workflow-v1/complete-workflow-derivation.json","blob_sha":"1bc9de1113bc881c25232efa7cb14fa6e4b47bd6","bytes":434542,"sha256":"792450ed38c383f7ae78102d45785ef41da0257491aa96b92df85416512821dd"};
  const reviewPin = {"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-backward-workflow-v1/review.js","blob_sha":"9bce341833da8301e6ee36e29eed0696563ae0bb","bytes":17625,"sha256":"4ab15b6f4d7302ec34a1b96a0573bdea881ff4824a6f439d3eefcbfbec455684"};
  const findingPin = {"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-backward-workflow-v1/hosted-review.json","blob_sha":"bc3036ca3744f2b3bd0f3065dcfe6d8aa9c49ba5","bytes":244444,"sha256":"781659719f5c5efb2982d991a5396737c10cbd47d53e2e8b91242ce9772cc44f"};
  function exact(pin, raw) {
    const got = H.identity(raw);
    if (!["blob_sha","bytes","sha256"].every(k => got[k] === pin[k])) throw new Error("complete entry input identity: " + pin.path);
  }
  const derivationRaw = await IO.read(derivationPin);
  exact(derivationPin, derivationRaw);
  const reviewRaw = await IO.read(reviewPin);
  exact(reviewPin, reviewRaw);
  const review = Function(reviewRaw + "\n;return reviewEmptyPageBackwardWorkflow;")();
  const actual = await review(IO, H, JSON.parse(derivationRaw));
  const sealedRaw = await IO.read(findingPin);
  exact(findingPin, sealedRaw);
  if (JSON.stringify(actual, null, 2) + "\n" !== sealedRaw) throw new Error("entire ordinary workflow hosted finding is not byte-identical");
  return actual;
}
