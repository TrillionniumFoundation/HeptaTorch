async function runEmptyPageColdEntry(IO, H) {
  const program = {"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-cold-workflow-v1/review_workflow.js","blob_sha":"4266fc89bad92b5356736c1ed77f6ee4e629c70b","bytes":20284,"sha256":"9e3d97fee095fd86749b5466bc97a35f7e22494c50d28dfee3cd7d5598c23c0a"};
  const derivation = {"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-cold-workflow-v1/complete-workflow-derivation.json","blob_sha":"f66d28ab18be18088ce621e31b15ee6680cbda75","bytes":365041,"sha256":"12621f61041deea8edb6ea441fc64af80a3a29ca909bf995304674e08b17001e"};
  const sealed = {"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-cold-workflow-v1/hosted-workflow-review.json","blob_sha":"443a3ec3f98f880e4aba2614922ed87ceae31c93","bytes":61805,"sha256":"bea51b0ab6063dc983068ded43a771e3e73ec8e39694bc4fdf9098a7633c2224"};
  const raw = await IO.read(program);
  const fresh = await Function(raw + ";return runEmptyPageColdReview")()(IO, H, derivation);
  const original = await IO.read(sealed);
  function canonical(x) {
    if (Array.isArray(x)) return x.map(canonical);
    if (x && typeof x === "object") return Object.fromEntries(Object.keys(x).sort().map(k => [k, canonical(x[k])]));
    return x;
  }
  const bytes = JSON.stringify(canonical(fresh), null, 2) + "\n";
  if (bytes !== original) throw Error("complete independently replayed workflow finding differs");
  const actual = H.identity(bytes);
  if (actual.blob_sha !== sealed.blob_sha || actual.bytes !== sealed.bytes || actual.sha256 !== sealed.sha256)
    throw Error("complete independently replayed workflow finding identity differs");
  return fresh;
}
